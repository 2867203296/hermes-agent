#!/usr/bin/env python3
"""
Industrial Protocols MCP Bridge — AI Agent 操控工业设备的 MCP Server

协议: MCP stdio (stdin/stdout JSON-RPC 2.0)
架构: AI Agent → MCP Server → Modbus TCP/RTU / OPC UA → 工业硬件

支持: Modbus TCP (pymodbus) + OPC UA (asyncua)
灵感: s7-mcp-bridge (西门子 PLC) 的三层桥接模式
"""

import json
import sys
import logging
from typing import Any

logging.basicConfig(
    level=logging.DEBUG,
    filename="industrial_protocols.log",
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("industrial-mcp")

# ─── Modbus ─────────────────────────────────────
try:
    from pymodbus.client import ModbusTcpClient as _ModbusClient
    MODBUS_OK = True
    log.info("pymodbus loaded")
except ImportError:
    _ModbusClient = None  # type: ignore
    MODBUS_OK = False
    log.warning("pymodbus not installed")

# ─── OPC UA ─────────────────────────────────────
try:
    from asyncua import Client as _OPCUAClient, ua
    OPCUA_OK = True
    log.info("asyncua loaded")
except ImportError:
    _OPCUAClient = None  # type: ignore
    OPCUA_OK = False
    log.warning("asyncua not installed")

# ─── 全局连接池 ──────────────────────────────────
_modbus_connections: dict[str, Any] = {}
_opcua_connections: dict[str, Any] = {}

# ─── SPICE 引擎 ─────────────────────────────────
try:
    from spice_engine import generate_spice_netlist, dc_operating_point, run_simulation_checks
    SPICE_OK = True
    log.info("spice_engine loaded")
except ImportError:
    SPICE_OK = False
    log.warning("spice_engine not available")

# ─── 标签引擎 ─────────────────────────────────
try:
    from tag_engine import list_profiles, resolve_tag, resolve_raw_value, validate_write as tag_validate
    TAG_OK = True
    log.info("tag_engine loaded")
except ImportError:
    TAG_OK = False
    log.warning("tag_engine not available")

# ─── 写安全 ───────────────────────────────────
try:
    from write_safety import preview_write, confirm_write, reject_write
    SAFETY_OK = True
    log.info("write_safety loaded")
except ImportError:
    SAFETY_OK = False
    log.warning("write_safety not available")

# ─── 诊断告警 ─────────────────────────────────
try:
    from diagnostics import log_data_point, get_trend, check_alarm, diagnostic_check
    DIAG_OK = True
    log.info("diagnostics loaded")
except ImportError:
    DIAG_OK = False
    log.warning("diagnostics not available")

# ─── 多设备编排 ───────────────────────────────
try:
    from orchestrator import create_device_group, list_device_groups, get_group_status, simulate_poll_group, stop_polling
    ORCH_OK = True
    log.info("orchestrator loaded")
except ImportError:
    ORCH_OK = False
    log.warning("orchestrator not available")

# ─── 告警推送+配方 ───────────────────────────
try:
    from alarm_recipes import push_alarm, get_pending_alarms, acknowledge_alarm, save_recipe, load_recipe, list_recipes, compare_recipe
    ALARM_RECIPE_OK = True
    log.info("alarm_recipes loaded")
except ImportError:
    ALARM_RECIPE_OK = False
    log.warning("alarm_recipes not available")

# ─── 设计闭环 ─────────────────────────────────
try:
    from closed_loop import closed_loop_verify
    CLOSED_LOOP_OK = True
    log.info("closed_loop loaded")
except ImportError:
    CLOSED_LOOP_OK = False
    log.warning("closed_loop not available")


# ══════════════════════════════════════════════════════
#  Modbus Tools
# ══════════════════════════════════════════════════════

def modbus_connect(host: str = "127.0.0.1", port: int = 502, conn_id: str = "default") -> dict:
    """连接 Modbus TCP 设备"""
    if not MODBUS_OK:
        return {"ok": False, "error": "pymodbus 未安装"}
    client = _ModbusClient(host, port=port, timeout=5)
    if client.connect():
        _modbus_connections[conn_id] = client
        return {"ok": True, "conn_id": conn_id, "host": host, "port": port}
    return {"ok": False, "error": f"连接 {host}:{port} 失败"}


def modbus_read_coils(address: int, count: int = 1, conn_id: str = "default") -> dict:
    """读取线圈状态 (功能码 01)"""
    client = _modbus_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    result = client.read_coils(address, count)
    if result.isError():
        return {"ok": False, "error": str(result)}
    return {"ok": True, "values": result.bits[:count], "address": address, "count": count}


def modbus_read_discrete_inputs(address: int, count: int = 1, conn_id: str = "default") -> dict:
    """读取离散输入 (功能码 02)"""
    client = _modbus_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    result = client.read_discrete_inputs(address, count)
    if result.isError():
        return {"ok": False, "error": str(result)}
    return {"ok": True, "values": result.bits[:count], "address": address, "count": count}


def modbus_read_holding_registers(address: int, count: int = 1, conn_id: str = "default") -> dict:
    """读取保持寄存器 (功能码 03)"""
    client = _modbus_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    result = client.read_holding_registers(address, count)
    if result.isError():
        return {"ok": False, "error": str(result)}
    return {"ok": True, "values": result.registers[:count], "address": address, "count": count}


def modbus_read_input_registers(address: int, count: int = 1, conn_id: str = "default") -> dict:
    """读取输入寄存器 (功能码 04)"""
    client = _modbus_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    result = client.read_input_registers(address, count)
    if result.isError():
        return {"ok": False, "error": str(result)}
    return {"ok": True, "values": result.registers[:count], "address": address, "count": count}


def modbus_write_coil(address: int, value: bool, conn_id: str = "default") -> dict:
    """写入线圈 (功能码 05)"""
    client = _modbus_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    result = client.write_coil(address, value)
    if result.isError():
        return {"ok": False, "error": str(result)}
    return {"ok": True, "address": address, "value": value}


def modbus_write_register(address: int, value: int, conn_id: str = "default") -> dict:
    """写入保持寄存器 (功能码 06)"""
    client = _modbus_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    result = client.write_register(address, value)
    if result.isError():
        return {"ok": False, "error": str(result)}
    return {"ok": True, "address": address, "value": value}


def modbus_scan_range(start: int = 1, end: int = 10, conn_id: str = "default") -> dict:
    """扫描 Modbus 地址范围，发现活动从站设备"""
    client = _modbus_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    found = []
    for addr in range(start, end + 1):
        try:
            client.unit_id = addr
            result = client.read_holding_registers(0, 1)
            if not result.isError():
                found.append(addr)
        except Exception:
            pass
    return {"ok": True, "devices_found": found, "range": [start, end]}


def modbus_disconnect(conn_id: str = "default") -> dict:
    """断开 Modbus 连接"""
    client = _modbus_connections.pop(conn_id, None)
    if client:
        client.close()
    return {"ok": True, "conn_id": conn_id}


# ══════════════════════════════════════════════════════
#  OPC UA Tools
# ══════════════════════════════════════════════════════

async def opcua_connect(endpoint: str = "opc.tcp://127.0.0.1:4840", conn_id: str = "default") -> dict:
    """连接 OPC UA 服务器"""
    if not OPCUA_OK:
        return {"ok": False, "error": "asyncua 未安装"}
    client = _OPCUAClient(endpoint)
    await client.connect()
    _opcua_connections[conn_id] = client
    return {"ok": True, "conn_id": conn_id, "endpoint": endpoint}


async def opcua_read_node(node_id: str, conn_id: str = "default") -> dict:
    """读取 OPC UA 节点值"""
    client = _opcua_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    node = client.get_node(node_id)
    value = await node.read_value()
    dtype = await node.read_data_type_as_variant_type()
    return {"ok": True, "node_id": node_id, "value": value, "type": str(dtype)}


async def opcua_write_node(node_id: str, value: Any, conn_id: str = "default") -> dict:
    """写入 OPC UA 节点值"""
    client = _opcua_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}
    node = client.get_node(node_id)
    await node.write_value(value)
    return {"ok": True, "node_id": node_id, "value": value}


async def opcua_browse(node_id: str = "i=84", depth: int = 1, conn_id: str = "default") -> dict:
    """浏览 OPC UA 节点树 (默认从 Root 开始)"""
    client = _opcua_connections.get(conn_id)
    if not client:
        return {"ok": False, "error": f"未连接: {conn_id}"}

    def _browse(node, current_depth, max_depth):
        if current_depth > max_depth:
            return []
        results = []
        for child in node.get_children():
            info = {
                "node_id": child.nodeid.to_string(),
                "browse_name": child.get_browse_name().to_string(),
                "class": child.get_node_class().name,
            }
            try:
                info["value"] = child.read_value()
            except Exception:
                info["value"] = None
            if current_depth < max_depth:
                info["children"] = _browse(child, current_depth + 1, max_depth)
            results.append(info)
        return results

    node = client.get_node(node_id)
    tree = _browse(node, 1, depth)
    return {"ok": True, "root": node_id, "depth": depth, "nodes": tree}


async def opcua_list_endpoints(host: str = "127.0.0.1", port: int = 4840) -> dict:
    """发现 OPC UA 端点"""
    if not OPCUA_OK:
        return {"ok": False, "error": "asyncua 未安装"}
    url = f"opc.tcp://{host}:{port}"
    try:
        endpoints = await _OPCUAClient.get_endpoints(url)
        result = []
        for ep in endpoints:
            result.append({
                "endpoint_url": ep.EndpointUrl,
                "security_mode": str(ep.SecurityMode),
                "security_policy_uri": ep.SecurityPolicyUri,
            })
        return {"ok": True, "server_url": url, "endpoints": result}
    except Exception as e:
        return {"ok": False, "error": str(e)}


async def opcua_disconnect(conn_id: str = "default") -> dict:
    """断开 OPC UA 连接"""
    client = _opcua_connections.pop(conn_id, None)
    if client:
        await client.disconnect()
    return {"ok": True, "conn_id": conn_id}


# ══════════════════════════════════════════════════════
#  SPICE Simulation Tools
# ══════════════════════════════════════════════════════

def spice_generate_from_template(template_name: str = "stm32f103_minimal") -> dict:
    """从模板生成 SPICE 网表"""
    import os
    if not SPICE_OK:
        return {"ok": False, "error": "spice_engine 不可用"}
    template_path = f"D:/Hermes/kicad-mcp-bridge/templates/{template_name}.json"
    if not os.path.exists(template_path):
        return {"ok": False, "error": f"模板不存在: {template_name}"}
    try:
        with open(template_path, "r") as f:
            data = json.load(f)
        netlist = generate_spice_netlist(
            data.get("components", []),
            data.get("connections", []),
            title=data.get("name", template_name),
        )
        return {"ok": True, "netlist": netlist, "template": template_name}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def spice_dc_analysis(netlist: str) -> dict:
    """DC 工作点分析"""
    if not SPICE_OK:
        return {"ok": False, "error": "spice_engine 不可用"}
    return dc_operating_point(netlist)


def spice_run_checks(template_name: str = "stm32f103_minimal") -> dict:
    """仿真检查——生成网表→DC分析→门控检查"""
    import os
    if not SPICE_OK:
        return {"ok": False, "error": "spice_engine 不可用"}
    template_path = f"D:/Hermes/kicad-mcp-bridge/templates/{template_name}.json"
    if not os.path.exists(template_path):
        return {"ok": False, "error": f"模板不存在: {template_name}"}
    try:
        with open(template_path, "r") as f:
            data = json.load(f)
        netlist = generate_spice_netlist(
            data.get("components", []),
            data.get("connections", []),
            title=data.get("name", template_name),
        )
        dc = dc_operating_point(netlist)
        checks = run_simulation_checks(dc, data.get("components", []), data.get("connections", []))
        return {"ok": True, "netlist": netlist, "dc": dc, "checks": checks}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ══════════════════════════════════════════════════════
#  Device Tag & Safety & Diagnostics Tools
# ══════════════════════════════════════════════════════

def tool_list_profiles() -> dict:
    """列出所有设备标签模板"""
    if not TAG_OK:
        return {"ok": False, "error": "tag_engine 不可用"}
    return list_profiles()


def tool_resolve_tag(address: str, profile: str) -> dict:
    """解析寄存器地址→人类可读标签"""
    if not TAG_OK:
        return {"ok": False, "error": "tag_engine 不可用"}
    return resolve_tag(address, profile)


def tool_resolve_value(address: str, raw_value: str, profile: str) -> dict:
    """解析原始值→工程值（带量纲转换）"""
    if not TAG_OK:
        return {"ok": False, "error": "tag_engine 不可用"}
    try:
        v = int(raw_value)
    except ValueError:
        v = raw_value.lower() in ("true", "1", "on")
    return resolve_raw_value(address, v, profile)


def tool_validate_write(address: str, value: str, profile: str) -> dict:
    """写入前安全校验（范围检查+只读保护）"""
    if not TAG_OK:
        return {"ok": False, "error": "tag_engine 不可用"}
    try:
        v = float(value)
    except ValueError:
        v = value.lower() in ("true", "1", "on")
    return tag_validate(address, v, profile)


def tool_preview_write(operations_json: str, device: str = "default") -> dict:
    """预览写操作→返回safetyToken"""
    if not SAFETY_OK:
        return {"ok": False, "error": "write_safety 不可用"}
    try:
        ops = json.loads(operations_json)
    except json.JSONDecodeError:
        return {"ok": False, "error": "operations_json 格式错误"}
    return preview_write(ops, device)


def tool_confirm_write(token: str) -> dict:
    """确认执行写操作"""
    if not SAFETY_OK:
        return {"ok": False, "error": "write_safety 不可用"}
    return confirm_write(token)


def tool_diagnostic_check(profile: str, values_json: str) -> dict:
    """综合诊断检查（告警+建议）"""
    if not DIAG_OK:
        return {"ok": False, "error": "diagnostics 不可用"}
    try:
        values = json.loads(values_json)
    except json.JSONDecodeError:
        return {"ok": False, "error": "values_json 格式错误"}
    return diagnostic_check(profile, values)


def tool_get_trend(tag: str, window_seconds: str = "300") -> dict:
    """获取趋势数据"""
    if not DIAG_OK:
        return {"ok": False, "error": "diagnostics 不可用"}
    return get_trend(tag, float(window_seconds))


# ══════════════════════════════════════════════════════
#  Orchestrator & Alarm & Recipe Tools
# ══════════════════════════════════════════════════════

def tool_create_group(name: str, devices_json: str, profile: str = "generic_plc_io", interval: str = "5") -> dict:
    """创建设备组（批量管理多台设备）"""
    if not ORCH_OK:
        return {"ok": False, "error": "orchestrator 不可用"}
    try:
        devices = json.loads(devices_json)
    except json.JSONDecodeError:
        return {"ok": False, "error": "devices_json 格式错误"}
    return create_device_group(name, devices, profile, float(interval))


def tool_list_groups() -> dict:
    """列出所有设备组"""
    if not ORCH_OK:
        return {"ok": False, "error": "orchestrator 不可用"}
    return list_device_groups()


def tool_group_status(name: str) -> dict:
    """获取设备组详细状态"""
    if not ORCH_OK:
        return {"ok": False, "error": "orchestrator 不可用"}
    return get_group_status(name)


def tool_poll_group(name: str) -> dict:
    """批量轮询设备组"""
    if not ORCH_OK:
        return {"ok": False, "error": "orchestrator 不可用"}
    return simulate_poll_group(name)


def tool_push_alarm(device: str, tag: str, value: str, level: str, message: str, group: str = "default") -> dict:
    """推送告警到队列"""
    if not ALARM_RECIPE_OK:
        return {"ok": False, "error": "alarm_recipes 不可用"}
    return push_alarm(device, tag, float(value), level, message, group)


def tool_pending_alarms(limit: str = "20") -> dict:
    """获取未确认告警列表"""
    if not ALARM_RECIPE_OK:
        return {"ok": False, "error": "alarm_recipes 不可用"}
    return get_pending_alarms(int(limit))


def tool_ack_alarm(alarm_id: str) -> dict:
    """确认告警"""
    if not ALARM_RECIPE_OK:
        return {"ok": False, "error": "alarm_recipes 不可用"}
    return acknowledge_alarm(alarm_id)


def tool_save_recipe(name: str, params_json: str, description: str = "") -> dict:
    """保存配方"""
    if not ALARM_RECIPE_OK:
        return {"ok": False, "error": "alarm_recipes 不可用"}
    try:
        params = json.loads(params_json)
    except json.JSONDecodeError:
        return {"ok": False, "error": "params_json 格式错误"}
    return save_recipe(name, params, description)


def tool_load_recipe(name: str) -> dict:
    """加载配方"""
    if not ALARM_RECIPE_OK:
        return {"ok": False, "error": "alarm_recipes 不可用"}
    return load_recipe(name)


def tool_list_recipes() -> dict:
    """列出所有配方"""
    if not ALARM_RECIPE_OK:
        return {"ok": False, "error": "alarm_recipes 不可用"}
    return list_recipes()


def tool_compare_recipe(name: str, current_json: str) -> dict:
    """对比配方与当前值"""
    if not ALARM_RECIPE_OK:
        return {"ok": False, "error": "alarm_recipes 不可用"}
    try:
        current = json.loads(current_json)
    except json.JSONDecodeError:
        return {"ok": False, "error": "current_json 格式错误"}
    return compare_recipe(name, current)


# ══════════════════════════════════════════════════════
#  Design Closed Loop
# ══════════════════════════════════════════════════════

def tool_closed_loop(template: str) -> dict:
    """设计验证闭环：SPICE→IPC线宽→DFM→门控→修复命令"""
    if not CLOSED_LOOP_OK:
        return {"ok": False, "error": "closed_loop 不可用"}
    return closed_loop_verify(template)


# ══════════════════════════════════════════════════════
#  MCP 协议处理 (stdio)
# ══════════════════════════════════════════════════════

TOOLS = {
    # Modbus
    "modbus_connect": {
        "fn": modbus_connect,
        "description": "连接 Modbus TCP 设备（PLC/仪表/IO模块）",
        "params": ["host", "port", "conn_id"],
    },
    "modbus_read_coils": {
        "fn": modbus_read_coils,
        "description": "读取线圈状态（功能码01），如继电器输出/DQ",
        "params": ["address", "count", "conn_id"],
    },
    "modbus_read_discrete_inputs": {
        "fn": modbus_read_discrete_inputs,
        "description": "读取离散输入（功能码02），如按钮/限位开关",
        "params": ["address", "count", "conn_id"],
    },
    "modbus_read_holding_registers": {
        "fn": modbus_read_holding_registers,
        "description": "读取保持寄存器（功能码03），如设定值/参数",
        "params": ["address", "count", "conn_id"],
    },
    "modbus_read_input_registers": {
        "fn": modbus_read_input_registers,
        "description": "读取输入寄存器（功能码04），如AI模拟量",
        "params": ["address", "count", "conn_id"],
    },
    "modbus_write_coil": {
        "fn": modbus_write_coil,
        "description": "写入线圈（功能码05），控制继电器开/关",
        "params": ["address", "value", "conn_id"],
    },
    "modbus_write_register": {
        "fn": modbus_write_register,
        "description": "写入保持寄存器（功能码06），设置参数",
        "params": ["address", "value", "conn_id"],
    },
    "modbus_scan_range": {
        "fn": modbus_scan_range,
        "description": "扫描 Modbus 地址范围，发现活动从站设备",
        "params": ["start", "end", "conn_id"],
    },
    "modbus_disconnect": {
        "fn": modbus_disconnect,
        "description": "断开 Modbus 连接",
        "params": ["conn_id"],
    },
    # OPC UA
    "opcua_connect": {
        "fn": opcua_connect,
        "description": "连接 OPC UA 服务器（PLC/DCS/SCADA）",
        "params": ["endpoint", "conn_id"],
        "async": True,
    },
    "opcua_read_node": {
        "fn": opcua_read_node,
        "description": "读取 OPC UA 节点值（变量/属性）",
        "params": ["node_id", "conn_id"],
        "async": True,
    },
    "opcua_write_node": {
        "fn": opcua_write_node,
        "description": "写入 OPC UA 节点值",
        "params": ["node_id", "value", "conn_id"],
        "async": True,
    },
    "opcua_browse": {
        "fn": opcua_browse,
        "description": "浏览 OPC UA 节点树，发现可用数据点",
        "params": ["node_id", "depth", "conn_id"],
        "async": True,
    },
    "opcua_list_endpoints": {
        "fn": opcua_list_endpoints,
        "description": "发现 OPC UA 服务器端点及安全策略",
        "params": ["host", "port"],
        "async": True,
    },
    "opcua_disconnect": {
        "fn": opcua_disconnect,
        "description": "断开 OPC UA 连接",
        "params": ["conn_id"],
        "async": True,
    },
    # SPICE Simulation
    "spice_generate_netlist": {
        "fn": spice_generate_from_template,
        "description": "从模板生成 SPICE 网表（电阻网络+电压源）",
        "params": ["template_name"],
    },
    "spice_dc_analysis": {
        "fn": spice_dc_analysis,
        "description": "DC 工作点分析，计算节点电压和支路电流",
        "params": ["netlist"],
    },
    "spice_run_checks": {
        "fn": spice_run_checks,
        "description": "SPICE 仿真检查：网表→DC分析→门控，验证设计正确性",
        "params": ["template_name"],
    },
    # Device Tag & Safety
    "device_list_profiles": {
        "fn": tool_list_profiles,
        "description": "列出所有设备标签模板（变频器/温度传感器/PLC等）",
        "params": [],
    },
    "device_resolve_tag": {
        "fn": tool_resolve_tag,
        "description": "解析Modbus地址→人类可读标签（如40001→FREQUENCY_CMD）",
        "params": ["address", "profile"],
    },
    "device_resolve_value": {
        "fn": tool_resolve_value,
        "description": "原始值→工程值（含量纲，如5000→50.0Hz）",
        "params": ["address", "raw_value", "profile"],
    },
    "device_validate_write": {
        "fn": tool_validate_write,
        "description": "写入前安全校验（范围+只读保护）",
        "params": ["address", "value", "profile"],
    },
    "write_preview": {
        "fn": tool_preview_write,
        "description": "预览写操作→返回safetyToken（对标西门子preview→confirm机制）",
        "params": ["operations_json", "device"],
    },
    "write_confirm": {
        "fn": tool_confirm_write,
        "description": "确认执行写操作（token一次性使用，防重放）",
        "params": ["token"],
    },
    "diag_check": {
        "fn": tool_diagnostic_check,
        "description": "综合设备诊断：告警+故障建议",
        "params": ["profile", "values_json"],
    },
    "diag_trend": {
        "fn": tool_get_trend,
        "description": "获取数据趋势（当前值/最大/最小/平均/趋势方向）",
        "params": ["tag", "window_seconds"],
    },
    # Multi-Device Orchestrator
    "group_create": {
        "fn": tool_create_group,
        "description": "创建设备组（一次管理多台同型设备）",
        "params": ["name", "devices_json", "profile", "interval"],
    },
    "group_list": {
        "fn": tool_list_groups,
        "description": "列出所有设备组及在线状态",
        "params": [],
    },
    "group_status": {
        "fn": tool_group_status,
        "description": "获取设备组详细状态（每台设备在线/告警/关键指标）",
        "params": ["name"],
    },
    "group_poll": {
        "fn": tool_poll_group,
        "description": "批量轮询设备组所有设备",
        "params": ["name"],
    },
    # Alarm Push
    "alarm_push": {
        "fn": tool_push_alarm,
        "description": "推送告警（设备/标签/值/级别/消息）→队列",
        "params": ["device", "tag", "value", "level", "message", "group"],
    },
    "alarm_pending": {
        "fn": tool_pending_alarms,
        "description": "获取未确认告警列表",
        "params": ["limit"],
    },
    "alarm_ack": {
        "fn": tool_ack_alarm,
        "description": "确认告警（标记已处理）",
        "params": ["alarm_id"],
    },
    # Recipe Management
    "recipe_save": {
        "fn": tool_save_recipe,
        "description": "保存配方（预定义参数集）",
        "params": ["name", "params_json", "description"],
    },
    "recipe_load": {
        "fn": tool_load_recipe,
        "description": "加载配方",
        "params": ["name"],
    },
    "recipe_list": {
        "fn": tool_list_recipes,
        "description": "列出所有配方（含预置：低速/正常/高速/停机）",
        "params": [],
    },
    "recipe_compare": {
        "fn": tool_compare_recipe,
        "description": "对比配方与当前值，显示差异",
        "params": ["name", "current_json"],
    },
    # Design Closed Loop
    "design_verify": {
        "fn": tool_closed_loop,
        "description": "设计验证闭环：SPICE仿真→IPC线宽→DFM→门控→修复命令",
        "params": ["template"],
    },
}


def handle_request(req: dict) -> dict:
    """处理 MCP JSON-RPC 请求"""
    import asyncio

    req_id = req.get("id")
    method = req.get("method", "")

    if method == "tools/list":
        tools_list = []
        for name, info in TOOLS.items():
            tools_list.append({
                "name": name,
                "description": info["description"],
                "inputSchema": {
                    "type": "object",
                    "properties": {p: {"type": "string"} for p in info.get("params", [])},
                },
            })
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools_list}}

    if method == "tools/call":
        params = req.get("params", {})
        tool_name = params.get("name", "")
        tool_args = params.get("arguments", {})

        if tool_name not in TOOLS:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}}

        tool = TOOLS[tool_name]
        fn = tool["fn"]
        try:
            valid_args = {k: v for k, v in tool_args.items() if k in tool.get("params", [])}
            if tool.get("async"):
                result = asyncio.run(fn(**valid_args))
            else:
                result = fn(**valid_args)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}}
        except Exception as e:
            log.exception(f"Tool {tool_name} failed")
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)}]}}

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    log.info("Industrial Protocols MCP Bridge starting (stdio)")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = handle_request(req)
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
        except json.JSONDecodeError:
            log.warning(f"Invalid JSON: {line}")
        except Exception:
            log.exception("Handler crashed")


if __name__ == "__main__":
    main()
