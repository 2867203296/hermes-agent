"""
设备标签映射引擎 — 让 AI 认识寄存器/线圈的含义
支持：自定义 JSON 设备描述文件 + 常用设备模板
"""

import json
import os
from typing import Any

# 设备配置文件目录
PROFILES_DIR = os.path.join(os.path.dirname(__file__), "device_profiles")
os.makedirs(PROFILES_DIR, exist_ok=True)

# 预置常用设备模板
BUILTIN_TEMPLATES = {
    "generic_temperature_sensor": {
        "type": "温度传感器",
        "registers": {
            "40001": {"tag": "TEMP_C", "type": "int16", "unit": "°C", "scale": 0.1, "rw": "r"},
            "40002": {"tag": "TEMP_F", "type": "int16", "unit": "°F", "scale": 0.1, "rw": "r"},
            "40003": {"tag": "HUMIDITY", "type": "uint16", "unit": "%RH", "scale": 0.1, "rw": "r"},
        }
    },
    "generic_pressure_transmitter": {
        "type": "压力变送器",
        "registers": {
            "40001": {"tag": "PRESSURE", "type": "uint16", "unit": "kPa", "scale": 0.01, "rw": "r"},
            "40002": {"tag": "TEMP_C", "type": "int16", "unit": "°C", "scale": 0.1, "rw": "r"},
            "40003": {"tag": "ZERO_TRIM", "type": "uint16", "unit": "", "scale": 1, "rw": "rw"},
        }
    },
    "generic_flow_meter": {
        "type": "流量计",
        "registers": {
            "40001": {"tag": "FLOW_RATE", "type": "uint16", "unit": "m³/h", "scale": 0.001, "rw": "r"},
            "40002": {"tag": "TOTAL_FLOW", "type": "uint32", "unit": "m³", "scale": 0.001, "rw": "r"},
            "40003": {"tag": "TEMP_C", "type": "int16", "unit": "°C", "scale": 0.1, "rw": "r"},
        }
    },
    "generic_vfd": {
        "type": "变频器",
        "registers": {
            "40001": {"tag": "FREQUENCY_CMD", "type": "uint16", "unit": "Hz", "scale": 0.01, "rw": "rw", "safe_min": 0, "safe_max": 60},
            "40002": {"tag": "FREQUENCY_FB", "type": "uint16", "unit": "Hz", "scale": 0.01, "rw": "r"},
            "40003": {"tag": "CURRENT", "type": "uint16", "unit": "A", "scale": 0.1, "rw": "r"},
            "40004": {"tag": "STATUS", "type": "uint16", "unit": "", "scale": 1, "rw": "r", "flags": {0: "STOP", 1: "RUN", 2: "FAULT"}},
            "00001": {"tag": "RUN_CMD", "type": "bool", "unit": "", "scale": 1, "rw": "rw"},
            "00002": {"tag": "STOP_CMD", "type": "bool", "unit": "", "scale": 1, "rw": "rw"},
            "00003": {"tag": "FAULT_RESET", "type": "bool", "unit": "", "scale": 1, "rw": "rw"},
        }
    },
    "generic_plc_io": {
        "type": "PLC IO模块",
        "registers": {
            "00001": {"tag": "EMERGENCY_STOP", "type": "bool", "unit": "", "scale": 1, "rw": "r", "description": "急停信号(常闭)"},
            "00002": {"tag": "MOTOR_RUNNING", "type": "bool", "unit": "", "scale": 1, "rw": "r", "description": "电机运行反馈"},
            "00003": {"tag": "CONVEYOR_RUN", "type": "bool", "unit": "", "scale": 1, "rw": "rw", "description": "传送带启停"},
            "40001": {"tag": "MOTOR_SPEED", "type": "uint16", "unit": "rpm", "scale": 1, "rw": "r"},
            "40002": {"tag": "TANK_LEVEL", "type": "uint16", "unit": "%", "scale": 0.1, "rw": "r"},
            "40003": {"tag": "SETPOINT", "type": "uint16", "unit": "", "scale": 1, "rw": "rw", "safe_min": 0, "safe_max": 100},
        }
    },
}


def load_profile(profile_name: str) -> dict | None:
    """加载设备标签配置文件"""
    # 先查内置模板
    if profile_name in BUILTIN_TEMPLATES:
        return BUILTIN_TEMPLATES[profile_name]
    # 再查自定义文件
    path = os.path.join(PROFILES_DIR, f"{profile_name}.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return None


def list_profiles() -> dict:
    """列出所有可用设备标签模板"""
    builtin = list(BUILTIN_TEMPLATES.keys())
    custom = [f.replace(".json", "") for f in os.listdir(PROFILES_DIR) if f.endswith(".json")]
    return {"builtin": builtin, "custom": custom, "total": len(builtin) + len(custom)}


def resolve_tag(address: str, profile_name: str) -> dict:
    """解析寄存器地址 → 人类可读标签"""
    profile = load_profile(profile_name)
    if not profile:
        return {"ok": False, "error": f"未知设备: {profile_name}"}
    reg = profile.get("registers", {}).get(address)
    if not reg:
        return {"ok": False, "error": f"地址 {address} 未在 {profile_name} 中定义"}
    return {"ok": True, "address": address, **reg}


def resolve_raw_value(address: str, raw_value: int | bool, profile_name: str) -> dict:
    """解析原始值 → 工程值（加量纲）"""
    tag_info = resolve_tag(address, profile_name)
    if not tag_info.get("ok"):
        return tag_info

    tag = tag_info
    raw = raw_value

    if tag["type"] == "bool":
        eng_value = bool(raw)
        display = "ON" if eng_value else "OFF"
        if "flags" in tag:
            display = tag["flags"].get(int(raw), display)
    else:
        eng_value = raw * tag.get("scale", 1)
        if tag["type"].startswith("int"):
            eng_value = int(eng_value) if eng_value == int(eng_value) else eng_value
        display = f"{eng_value}{tag.get('unit', '')}"

    return {
        "ok": True,
        "address": address,
        "tag": tag["tag"],
        "raw": raw_value,
        "value": eng_value,
        "display": display,
        "unit": tag.get("unit", ""),
        "type": tag["type"],
        "rw": tag.get("rw", "r"),
    }


def validate_write(address: str, value: float | bool, profile_name: str) -> dict:
    """写入前安全校验"""
    tag_info = resolve_tag(address, profile_name)
    if not tag_info.get("ok"):
        return tag_info

    tag = tag_info

    # 只读保护
    if tag.get("rw") == "r":
        return {"ok": False, "error": f"{tag['tag']} 是只读寄存器，禁止写入", "block": "READ_ONLY"}

    # 安全范围检查（直接比工程值）
    safe_min = tag.get("safe_min")
    safe_max = tag.get("safe_max")
    if safe_min is not None and isinstance(value, (int, float)):
        if value < safe_min:
            return {"ok": False, "error": f"{tag['tag']} 值 {value} 低于安全下限 {safe_min}", "block": "BELOW_MIN"}
        if value > safe_max:
            return {"ok": False, "error": f"{tag['tag']} 值 {value} 超过安全上限 {safe_max}", "block": "ABOVE_MAX"}

    return {"ok": True, "address": address, "tag": tag["tag"], "value": value, "safe": True}


# ═══════════════════════════════════════════
#  自测
# ═══════════════════════════════════════════
if __name__ == "__main__":
    print("=== Profiles ===")
    print(json.dumps(list_profiles(), ensure_ascii=False, indent=2))

    print("\n=== Resolve VFD tag 40001 ===")
    print(json.dumps(resolve_tag("40001", "generic_vfd"), ensure_ascii=False, indent=2))

    print("\n=== Resolve raw value ===")
    r = resolve_raw_value("40001", 5000, "generic_vfd")
    print(f"  原始值 5000 → {r['display']} ({r['value']} {r['unit']})")

    r2 = resolve_raw_value("00001", 1, "generic_vfd")
    print(f"  原始值 1 → {r2['display']}")

    r3 = resolve_raw_value("40004", 2, "generic_vfd")
    print(f"  原始值 2 → {r3['display']}")

    print("\n=== Write validation ===")
    v = validate_write("40001", 60, "generic_vfd")
    print(f"  写入 60Hz: {v['ok']}, tag={v.get('tag')}")

    v2 = validate_write("40001", 80, "generic_vfd")
    print(f"  写入 80Hz: {v2['ok']} — {v2.get('error')}")

    v3 = validate_write("00001", True, "generic_vfd")
    print(f"  写入 RUN_CMD=ON: {v3['ok']}")
