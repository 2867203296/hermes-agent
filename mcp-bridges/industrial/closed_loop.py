"""
设计验证闭环 — SPICE 仿真驱动 DRC 修复

流程: 模板→SPICE DC分析→IPC线宽校验→DFM检查→门控→修复建议
"""

import json
import os
import sys

# 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "kicad-mcp-bridge"))

from spice_engine import generate_spice_netlist, dc_operating_point, run_simulation_checks


def closed_loop_verify(template_name: str, board_params: dict = None) -> dict:
    """
    全闭环验证：仿真→IPC→DFM→门控→修复建议

    返回: 验证报告 + 可执行修复动作
    """
    if board_params is None:
        board_params = {}

    # 1. 加载模板
    template_path = f"D:/Hermes/kicad-mcp-bridge/templates/{template_name}.json"
    if not os.path.exists(template_path):
        return {"ok": False, "error": f"模板不存在: {template_name}"}

    with open(template_path, "r") as f:
        data = json.load(f)

    components = data.get("components", [])
    connections = data.get("connections", [])
    net_classes = data.get("net_classes", [])
    board = data.get("board", {})

    # 2. SPICE DC 分析
    vcc = board_params.get("vcc_voltage", 5.0)
    netlist = generate_spice_netlist(components, connections, title=data.get("name", template_name), vcc_voltage=vcc)
    dc_result = dc_operating_point(netlist)

    issues = []
    fixes = []
    all_pass = True

    if not dc_result.get("ok"):
        return {"ok": False, "error": f"DC 分析失败: {dc_result.get('error')}", "phase": "spice"}

    # 3. IPC-2221 线宽校验（基于仿真电流）
    currents = dc_result.get("currents", {})
    for comp_name, info in currents.items():
        i_ma = info.get("i_ma", 0)
        if i_ma <= 0:
            continue
        i_a = i_ma / 1000.0
        req_width, needs_plane, vias = _ipc_recommend(i_a)

        # 找对应网络
        net_name = _find_net_for_component(comp_name, connections)

        # 查 net_classes 中该网络的线宽要求
        current_width = _get_net_width(net_name, net_classes)

        if req_width > current_width:
            issues.append({
                "type": "IPC_TRACE_WIDTH",
                "net": net_name,
                "component": comp_name,
                "current_ma": i_ma,
                "required_width_mm": round(req_width, 3),
                "current_width_mm": current_width,
                "severity": "FAIL",
                "message": f"{net_name} 电流 {i_ma}mA，需要线宽 {req_width:.3f}mm，当前 {current_width}mm 不足",
            })
            all_pass = False
            fixes.append({
                "action": "adjust_trace_width",
                "net": net_name,
                "from": current_width,
                "to": round(req_width, 3),
                "hint": f"将 {net_name} 线宽从 {current_width}mm 调整为 {req_width:.3f}mm",
            })

    # 4. 去耦电容检查
    cap_issues = _check_bypass_caps(components, connections)
    for issue in cap_issues:
        issues.append(issue)
        if issue.get("severity") in ("FAIL", "WARN"):
            all_pass = False
        if "fix" in issue:
            fixes.append(issue["fix"])

    # 5. 门控总评
    gate_status = "PASS" if all_pass else "FAIL"
    if not dc_result.get("nodes", {}).get("VCC"):
        gate_status = "FAIL"
        issues.append({
            "type": "POWER_OPEN",
            "severity": "FAIL",
            "message": "VCC 节点无电压，电路可能开路",
        })

    # 6. 生成修复命令列表
    fix_commands = []
    for fix in fixes:
        if fix["action"] == "adjust_trace_width":
            fix_commands.append(f"kicad_add_net_class name={fix['net']} track_width={fix['to']}")
        elif fix["action"] == "move_cap":
            fix_commands.append(f"kicad_place_footprint reference={fix['cap']} x={fix['to_x']} y={fix['to_y']}")

    return {
        "ok": True,
        "template": template_name,
        "gate_status": gate_status,
        "spice_dc": {
            "nodes": dc_result.get("nodes", {}),
            "currents": {k: v for k, v in currents.items() if v.get("i_ma", 0) > 0},
            "total_power_mw": dc_result.get("total_power_mw", 0),
        },
        "issues": issues,
        "issue_count": len(issues),
        "fail_count": sum(1 for i in issues if i.get("severity") == "FAIL"),
        "fixes": fixes,
        "fix_commands": fix_commands,
        "summary": f"{'✅ 通过' if all_pass else '❌ 不通过'}: {len(issues)}个问题，{len(fixes)}个可自动修复",
    }


def _ipc_recommend(current_a: float) -> tuple:
    """IPC-2221 线宽推荐（简化版，不依赖 industrial_ai 模块）"""
    # 外层铜、10°C 温升、1oz 铜厚
    if current_a <= 0:
        return 0.15, False, 0

    # IPC-2221 外部层公式: I = 0.048 * dT^0.44 * A^0.725
    # 反解: width = (I / (0.048 * dT^0.44))^(1/0.725)
    dT = 10
    k = 0.048
    factor = k * (dT ** 0.44)
    area_mil2 = (current_a / factor) ** (1 / 0.725)
    # 1oz → 面积→宽度转化
    width_mil = area_mil2 / 1.378  # 1oz ≈ 1.378 mil 厚
    width_mm = width_mil * 0.0254

    needs_plane = width_mm > 5.0
    vias = max(1, int(current_a / 0.5))  # 每 0.5A 一个 0.3mm 过孔

    return round(max(0.15, width_mm), 3), needs_plane, vias


def _find_net_for_component(comp_ref: str, connections: list) -> str:
    """找元件对应的网络名"""
    for c in connections:
        if c.get("from") == comp_ref or c.get("to") == comp_ref:
            net = c.get("net", "")
            if net and net not in ("GND", "VCC", "+3V3", "+5V", "VIN"):
                return net
    return "VCC"


def _get_net_width(net_name: str, net_classes: list) -> float:
    """从 net_classes 获取线宽"""
    if not net_name:
        return 0.25
    for nc in net_classes:
        if nc.get("name") == net_name:
            return nc.get("track_width", 0.25)
    return 0.25  # 默认


def _check_bypass_caps(components: list, connections: list) -> list:
    """去耦电容距离检查"""
    issues = []
    # 找 IC（U 开头元件）和电容
    ics = [c for c in components if c["reference"].startswith("U")]
    caps = [c for c in components if c["reference"].startswith("C")]

    for ic in ics:
        ic_x, ic_y = ic["x"], ic["y"]
        ic_ref = ic["reference"]

        # 找连接到该 IC VDD/VCC 引脚的去耦电容
        vdd_nets = set()
        for conn in connections:
            if conn.get("from") == ic_ref and "VDD" in conn.get("net", "").upper():
                vdd_nets.add(conn.get("net"))
            if conn.get("to") == ic_ref and "VDD" in conn.get("net", "").upper():
                vdd_nets.add(conn.get("net"))

        for cap in caps:
            cap_x, cap_y = cap["x"], cap["y"]
            cap_ref = cap["reference"]

            # 检查电容是否连到 VDD 网络
            cap_connected = False
            for conn in connections:
                if (conn.get("from") == cap_ref or conn.get("to") == cap_ref) and conn.get("net") in vdd_nets:
                    cap_connected = True
                    break

            if not cap_connected:
                continue

            # 计算距离
            dist = ((cap_x - ic_x) ** 2 + (cap_y - ic_y) ** 2) ** 0.5

            if dist > 4:
                issues.append({
                    "type": "BYPASS_CAP_DISTANCE",
                    "ic": ic_ref,
                    "cap": cap_ref,
                    "distance_mm": round(dist, 1),
                    "limit_mm": 4,
                    "severity": "FAIL",
                    "message": f"{cap_ref} 距 {ic_ref} VDD 引脚 {dist:.1f}mm，超过 4mm 上限",
                    "fix": {
                        "action": "move_cap",
                        "cap": cap_ref,
                        "to_x": ic_x + 2,
                        "to_y": ic_y + 4,
                        "hint": f"将 {cap_ref} 移到 {ic_ref} 附近 (≤4mm)",
                    },
                })
            elif dist > 2:
                issues.append({
                    "type": "BYPASS_CAP_DISTANCE",
                    "ic": ic_ref,
                    "cap": cap_ref,
                    "distance_mm": round(dist, 1),
                    "limit_mm": 2,
                    "severity": "WARN",
                    "message": f"{cap_ref} 距 {ic_ref} VDD 引脚 {dist:.1f}mm，建议 ≤2mm",
                })

    return issues


# ═══════════════════════════════════════════
#  自测
# ═══════════════════════════════════════════
if __name__ == "__main__":
    # 测试 STM32 模板
    print("=== STM32F103 闭环验证 ===")
    result = closed_loop_verify("stm32f103_minimal")
    print(f"状态: {result['gate_status']}")
    print(f"节点电压: {result['spice_dc']['nodes']}")
    print(f"问题数: {result['issue_count']}, 不通过: {result['fail_count']}")
    for issue in result.get("issues", []):
        print(f"  [{issue['severity']}] {issue.get('type','')}: {issue.get('message','')}")

    print(f"\n修复建议: {len(result.get('fixes',[]))} 条")
    for fix in result.get("fixes", []):
        print(f"  → {fix.get('hint','')}")

    print(f"\n可执行命令:")
    for cmd in result.get("fix_commands", [])[:5]:
        print(f"  $ {cmd}")

    print("\n=== ESP32 闭环验证 ===")
    result2 = closed_loop_verify("esp32_minimal")
    print(f"状态: {result2['gate_status']}")
    print(f"问题: {result2['issue_count']}, 不通过: {result2['fail_count']}")
    for issue in result2.get("issues", [])[:3]:
        print(f"  [{issue['severity']}] {issue.get('message','')}")
