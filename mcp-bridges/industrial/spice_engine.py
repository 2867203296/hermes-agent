#!/usr/bin/env python3
"""
SPICE 仿真引擎 — 纯 Python 实现
- SPICE 网表生成 (从 KiCad 导出)
- DC 工作点分析 (节点电压法)
- 集成到硬门控系统

不依赖 ngspice，纯 Python 数值计算。
"""

import json
import math
from typing import Any


def generate_spice_netlist(
    components: list[dict],
    connections: list[dict],
    title: str = "Circuit",
    vcc_net: str = "VCC",
    vcc_voltage: float = 5.0,
    gnd_net: str = "GND",
) -> str:
    """从元件和连接信息生成 SPICE 网表"""
    lines = [f"* {title}", f"* Auto-generated SPICE netlist", ""]

    # 电压源
    lines.append(f"V1 {vcc_net} {gnd_net} DC {vcc_voltage}")

    # 元件
    for comp in components:
        ref = comp.get("reference", "?")
        value = comp.get("value", "?")
        comp_type = _guess_spice_type(ref, value)

        # 找连接
        nets = _find_component_nets(ref, connections)
        if len(nets) < 2:
            nets = [gnd_net, gnd_net]  # fallback

        if comp_type == "R":
            lines.append(f"{ref} {nets[0]} {nets[1]} {_parse_resistance(value)}")
        elif comp_type == "C":
            lines.append(f"{ref} {nets[0]} {nets[1]} {_parse_capacitance(value)}")
        elif comp_type == "L":
            lines.append(f"{ref} {nets[0]} {nets[1]} {_parse_inductance(value)}")
        elif comp_type == "D":
            lines.append(f"{ref} {nets[0]} {nets[1]} DMOD")
            lines.append(f".MODEL DMOD D (IS=1e-14)")

    lines.append(f".END")
    return "\n".join(lines)


def dc_operating_point(
    netlist: str,
) -> dict:
    """DC 工作点分析 — 简化节点电压法

    只处理线性电阻网络 + 一个 DC 电压源。
    """
    # 解析网表
    resistors = []
    voltage_source = None
    nodes: set[str] = set()

    for line in netlist.split("\n"):
        line = line.strip()
        if not line or line.startswith("*") or line.startswith("."):
            continue
        parts = line.split()
        if not parts:
            continue

        if parts[0].startswith("V") and "DC" in [p.upper() for p in parts]:
            # Extract voltage: find DC and take next token
            dc_idx = next(i for i, p in enumerate(parts) if p.upper() == "DC")
            v_val = float(parts[dc_idx + 1]) if dc_idx + 1 < len(parts) else 5.0
            voltage_source = {
                "name": parts[0],
                "p_node": parts[1],
                "n_node": parts[2],
                "voltage": v_val,
            }
            nodes.add(parts[1])
            nodes.add(parts[2])
        elif parts[0].startswith("R"):
            resistors.append({
                "name": parts[0],
                "n1": parts[1],
                "n2": parts[2],
                "value": float(parts[3]) if len(parts) > 3 else 1000,
            })
            nodes.add(parts[1])
            nodes.add(parts[2])

    nodes.discard("GND")
    nodes.discard("0")

    if not voltage_source:
        return {"ok": False, "error": "未找到电压源"}

    # 构建节点电压方程: G * V = I
    # 用简单方法：对每个非地节点建方程
    node_list = sorted(nodes)
    n = len(node_list)
    if n == 0:
        return {"ok": True, "nodes": {}, "currents": {}, "power": 0.0}

    node_to_idx = {name: i for i, name in enumerate(node_list)}

    # 构建导纳矩阵 G 和电流向量 I
    G_mat = [[0.0] * n for _ in range(n)]
    I_vec = [0.0] * n

    # 处理电阻
    for r in resistors:
        n1, n2 = r["n1"], r["n2"]
        g = 1.0 / r["value"] if r["value"] > 0 else 0

        if n1 == "GND" or n1 == "0":
            if n2 in node_to_idx:
                G_mat[node_to_idx[n2]][node_to_idx[n2]] += g
        elif n2 == "GND" or n2 == "0":
            if n1 in node_to_idx:
                G_mat[node_to_idx[n1]][node_to_idx[n1]] += g
        else:
            if n1 in node_to_idx and n2 in node_to_idx:
                i1, i2 = node_to_idx[n1], node_to_idx[n2]
                G_mat[i1][i1] += g
                G_mat[i1][i2] -= g
                G_mat[i2][i2] += g
                G_mat[i2][i1] -= g

    # 处理电压源 — 简单处理：VCC 节点电压 = Vcc
    vs = voltage_source
    vcc_val = vs["voltage"]
    p_node, n_node = vs["p_node"], vs["n_node"]

    # 如果 VCC 直接连接电压源正极，设固定电压
    if p_node in node_to_idx:
        idx = node_to_idx[p_node]
        for j in range(n):
            G_mat[idx][j] = 0.0
        G_mat[idx][idx] = 1.0
        I_vec[idx] = vcc_val

    if n_node in node_to_idx:
        idx = node_to_idx[n_node]
        for j in range(n):
            G_mat[idx][j] = 0.0
        G_mat[idx][idx] = 1.0
        I_vec[idx] = 0.0

    # 高斯消元求解
    try:
        V = _gauss_elimination(G_mat, I_vec)
    except Exception as e:
        return {"ok": False, "error": f"求解失败: {e}"}

    node_voltages = {name: round(v, 4) for name, v in zip(node_list, V)}
    if "VCC" in node_to_idx:
        node_voltages["VCC"] = round(V[node_to_idx["VCC"]], 4)

    # 计算支路电流和功率
    currents = {}
    total_power = 0.0
    for r in resistors:
        n1, n2 = r["n1"], r["n2"]
        v1 = node_voltages.get(n1, 0.0)
        v2 = node_voltages.get(n2, 0.0)
        i = (v1 - v2) / r["value"] if r["value"] > 0 else 0
        p = i * i * r["value"]
        currents[r["name"]] = {"i_ma": round(i * 1000, 3), "p_mw": round(p * 1000, 3)}
        total_power += p

    return {
        "ok": True,
        "nodes": node_voltages,
        "currents": currents,
        "total_power_mw": round(total_power * 1000, 3),
        "supply_voltage": vcc_val,
    }


def run_simulation_checks(
    dc_result: dict,
    components: list[dict],
    connections: list[dict],
) -> dict:
    """运行仿真后检查 — 馈入门控系统"""
    checks = []

    if not dc_result.get("ok"):
        return {"passed": False, "checks": [{"name": "DC分析", "status": "FAIL", "msg": dc_result.get("error")}]}

    nodes = dc_result.get("nodes", {})
    currents = dc_result.get("currents", {})

    # 检查1: VCC 电压是否正常
    vcc = nodes.get("VCC", 0)
    checks.append({
        "name": "VCC电压",
        "status": "PASS" if vcc > 0 else "FAIL",
        "value": f"{vcc}V",
        "msg": f"VCC={vcc}V" if vcc > 0 else "VCC 电压异常",
    })

    # 检查2: 总功耗
    power = dc_result.get("total_power_mw", 0)
    status = "PASS" if power > 0 else "WARN"
    checks.append({
        "name": "总功耗",
        "status": status,
        "value": f"{power}mW",
        "msg": f"总功耗 {power}mW" if power > 0 else "功耗为0，可能电路开路",
    })

    # 检查3: 去耦电容位置与 IC 距离
    # 已在 dfm.py 中实现

    # 检查4: IPC-2221 线宽
    # 已在 ipc.py 中实现

    all_pass = all(c["status"] == "PASS" for c in checks)
    return {
        "passed": all_pass,
        "checks": checks,
        "dc_analysis": dc_result,
    }


def _guess_spice_type(ref: str, value: str) -> str:
    """猜测 SPICE 元件类型"""
    pref = ref[0].upper() if ref else ""
    if pref == "R":
        return "R"
    if pref == "C":
        return "C"
    if pref == "L":
        return "L"
    if pref == "D" or "LED" in value.upper():
        return "D"
    # IC/模块用宏模型
    if pref in ("U", "J"):
        return None  # 不支持
    return "R"  # fallback


def _parse_resistance(value: str) -> str:
    """解析电阻值 -> 欧姆"""
    value = value.upper().strip()
    multipliers = {"K": 1e3, "M": 1e6, "R": 1, "": 1}
    try:
        # 10k → 10000
        num = float("".join(c for c in value if c.isdigit() or c == "."))
        suffix = "".join(c for c in value if c.isalpha())
        return str(int(num * multipliers.get(suffix[0] if suffix else "", 1)))
    except ValueError:
        return "1000"


def _parse_capacitance(value: str) -> str:
    """解析电容值 -> 法拉 (SPICE 格式)"""
    value = value.upper().strip()
    # 100nF → 100n, 10uF → 10u
    for unit in ["UF", "NF", "PF", "F"]:
        if value.endswith(unit):
            num = value[:-len(unit)]
            return f"{num}{unit[0].lower()}"
    return value


def _parse_inductance(value: str) -> str:
    """解析电感值"""
    value = value.upper().strip()
    if "UH" in value:
        return value.replace("UH", "u")
    return value


def _find_component_nets(ref: str, connections: list[dict]) -> list[str]:
    """查找元件连接的网络"""
    nets = []
    done_pads = set()
    for conn in connections:
        frm = conn.get("from", "")
        to = conn.get("to", "")
        net = conn.get("net", "")
        if frm == ref and conn.get("from_pad", "") not in done_pads:
            nets.append(net if net else to)
            done_pads.add(conn.get("from_pad", ""))
        elif to == ref and conn.get("to_pad", "") not in done_pads:
            nets.append(net if net else frm)
            done_pads.add(conn.get("to_pad", ""))
    return nets


def _gauss_elimination(A: list[list[float]], b: list[float]) -> list[float]:
    """高斯消元法求解线性方程组 Ax = b"""
    n = len(A)
    # 深拷贝
    a = [row[:] for row in A]
    b = b[:]

    for col in range(n):
        # 部分主元消去
        max_row = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[max_row][col]) < 1e-12:
            continue
        a[col], a[max_row] = a[max_row], a[col]
        b[col], b[max_row] = b[max_row], b[col]

        # 消元
        for row in range(col + 1, n):
            if abs(a[row][col]) < 1e-12:
                continue
            factor = a[row][col] / a[col][col]
            for j in range(col, n):
                a[row][j] -= factor * a[col][j]
            b[row] -= factor * b[col]

    # 回代
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        if abs(a[i][i]) < 1e-12:
            x[i] = 0.0
            continue
        s = sum(a[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (b[i] - s) / a[i][i]

    return x


# ═══════════════════════════════════════════
#  自测
# ═══════════════════════════════════════════
if __name__ == "__main__":
    # 简单分压电路: VCC(5V) → R1(1k) → R2(2k) → GND
    test_components = [
        {"reference": "R1", "value": "1k"},
        {"reference": "R2", "value": "2k"},
    ]
    test_connections = [
        {"from": "R1", "to": "VCC", "net": "VCC", "from_pad": "1", "to_pad": "1"},
        {"from": "R1", "to": "R2", "net": "Vmid", "from_pad": "2", "to_pad": "1"},
        {"from": "R2", "to": "GND", "net": "GND", "from_pad": "2", "to_pad": "2"},
    ]

    netlist = generate_spice_netlist(test_components, test_connections)
    print("=== SPICE Netlist ===")
    print(netlist)
    print()

    result = dc_operating_point(netlist)
    print("=== DC Analysis ===")
    for node, voltage in result.get("nodes", {}).items():
        print(f"  V({node}) = {voltage}V")
    for name, data in result.get("currents", {}).items():
        print(f"  I({name}) = {data['i_ma']}mA, P({name}) = {data['p_mw']}mW")

    checks = run_simulation_checks(result, test_components, test_connections)
    print(f"\n=== Checks: {'✅ PASS' if checks['passed'] else '❌ FAIL'} ===")
    for c in checks["checks"]:
        print(f"  [{c['status']}] {c['name']}: {c['msg']}")
