"""
多设备编排引擎 — 批量轮询 + 并行管理

功能：
- 设备组管理（同时连接多台 Modbus 设备）
- 批量轮询（定时扫描所有设备的关键寄存器）
- 设备状态汇总
"""

import json
import time
import threading
from typing import Any

# 设备组配置
_device_groups: dict[str, dict] = {}

# 轮询结果缓存
_poll_cache: dict[str, dict] = {}
_cache_lock = threading.Lock()

# 默认轮询间隔
DEFAULT_INTERVAL = 5.0


def create_device_group(
    name: str,
    devices: list[dict],
    profile: str = "generic_plc_io",
    poll_interval: float = DEFAULT_INTERVAL,
) -> dict:
    """
    创建设备组，批量管理多台同型设备。

    devices: [{"id": "pump_1", "host": "192.168.1.10", "port": 502}, ...]
    """
    for d in devices:
        d.setdefault("port", 502)
        d.setdefault("unit_id", 1)

    group = {
        "name": name,
        "devices": devices,
        "profile": profile,
        "poll_interval": poll_interval,
        "created_at": time.time(),
        "status": "idle",
        "device_count": len(devices),
    }
    _device_groups[name] = group
    _poll_cache[name] = {}

    return {"ok": True, "group": name, "devices": [d["id"] for d in devices], "profile": profile}


def list_device_groups() -> dict:
    """列出所有设备组"""
    groups = {}
    for name, group in _device_groups.items():
        # 统计在线状态
        online = sum(1 for d in group["devices"] if _poll_cache.get(name, {}).get(d["id"], {}).get("online"))
        groups[name] = {
            "device_count": group["device_count"],
            "online": online,
            "profile": group["profile"],
            "poll_interval": group["poll_interval"],
            "status": group["status"],
        }
    return {"ok": True, "groups": groups, "total": len(groups)}


def get_group_status(name: str) -> dict:
    """获取设备组详细状态"""
    group = _device_groups.get(name)
    if not group:
        return {"ok": False, "error": f"设备组不存在: {name}"}

    devices_status = []
    for d in group["devices"]:
        dev_id = d["id"]
        cache = _poll_cache.get(name, {}).get(dev_id, {})
        values = cache.get("values", {})
        alarms = cache.get("alarms", [])

        # 关键指标摘要
        summary = {}
        for tag, val in values.items():
            if tag in ("MOTOR_SPEED", "TANK_LEVEL", "CURRENT", "FREQUENCY_FB", "TEMP_C", "PRESSURE"):
                summary[tag] = val

        devices_status.append({
            "id": dev_id,
            "host": d["host"],
            "online": cache.get("online", False),
            "last_seen": cache.get("last_seen", 0),
            "alarm_count": len(alarms),
            "summary": summary,
        })

    online = sum(1 for d in devices_status if d["online"])
    alarm_total = sum(d["alarm_count"] for d in devices_status)

    return {
        "ok": True,
        "group": name,
        "profile": group["profile"],
        "total": len(devices_status),
        "online": online,
        "offline": len(devices_status) - online,
        "alarm_total": alarm_total,
        "devices": devices_status,
    }


def simulate_poll_group(name: str) -> dict:
    """
    模拟批量轮询（真实环境调用 modbus_read 系列工具）。
    这里用模拟数据演示编排逻辑。
    """
    import random

    group = _device_groups.get(name)
    if not group:
        return {"ok": False, "error": f"设备组不存在: {name}"}

    results = {}
    now = time.time()

    for d in group["devices"]:
        dev_id = d["id"]
        # 模拟 90% 在线率
        online = random.random() > 0.1

        if online:
            # 根据 profile 生成模拟数据
            if group["profile"] == "generic_plc_io":
                values = {
                    "MOTOR_SPEED": round(random.uniform(1400, 1480), 1),
                    "TANK_LEVEL": round(random.uniform(60, 85), 1),
                    "SETPOINT": 75.0,
                    "EMERGENCY_STOP": 0,
                }
            elif group["profile"] == "generic_vfd":
                values = {
                    "FREQUENCY_CMD": 50.0,
                    "FREQUENCY_FB": round(random.uniform(49.5, 50.2), 2),
                    "CURRENT": round(random.uniform(10, 15), 1),
                    "STATUS": 1,
                }
            else:
                values = {}

            # 诊断检查
            from diagnostics import diagnostic_check
            diag = diagnostic_check(group["profile"], values)

            entry = {
                "online": True,
                "last_seen": now,
                "values": values,
                "alarms": diag.get("alarms", []),
                "status": diag.get("status", "OK"),
            }
        else:
            entry = {
                "online": False,
                "last_seen": _poll_cache.get(name, {}).get(dev_id, {}).get("last_seen", 0),
                "values": {},
                "alarms": [{"message": f"{dev_id} 离线", "severity": "critical"}],
                "status": "OFFLINE",
            }

        with _cache_lock:
            if name not in _poll_cache:
                _poll_cache[name] = {}
            _poll_cache[name][dev_id] = entry

        results[dev_id] = {
            "online": entry["online"],
            "status": entry.get("status"),
            "alarm_count": len(entry.get("alarms", [])),
        }

    # 修改调度策略
    _schedule_next_poll(name)

    return {
        "ok": True,
        "group": name,
        "polled_at": now,
        "device_count": len(results),
        "online": sum(1 for r in results.values() if r["online"]),
        "results": results,
    }


def _schedule_next_poll(name: str):
    """安排下一次轮询（不阻塞）"""
    group = _device_groups.get(name)
    if not group:
        return
    interval = group.get("poll_interval", DEFAULT_INTERVAL)
    timer = threading.Timer(interval, lambda: simulate_poll_group(name))
    timer.daemon = True
    group["_timer"] = timer
    group["status"] = "running"
    timer.start()


def stop_polling(name: str) -> dict:
    """停止设备组轮询"""
    group = _device_groups.get(name)
    if not group:
        return {"ok": False, "error": f"设备组不存在: {name}"}
    timer = group.get("_timer")
    if timer:
        timer.cancel()
    group["status"] = "stopped"
    return {"ok": True, "group": name, "status": "stopped"}


# ═══════════════════════════════════════════
#  自测
# ═══════════════════════════════════════════
if __name__ == "__main__":
    # 创建水泵站设备组
    group1 = create_device_group("pump_station", [
        {"id": "pump_1", "host": "192.168.1.10"},
        {"id": "pump_2", "host": "192.168.1.11"},
        {"id": "pump_3", "host": "192.168.1.12"},
    ], profile="generic_plc_io")

    print("=== 设备组 ===")
    print(json.dumps(group1, ensure_ascii=False, indent=2))

    print("\n=== 批量轮询 ===")
    result = simulate_poll_group("pump_station")
    for dev_id, status in result["results"].items():
        print(f"  {dev_id}: online={status['online']}, status={status.get('status')}, alarms={status['alarm_count']}")

    print("\n=== 组状态 ===")
    status = get_group_status("pump_station")
    print(f"  总设备: {status['total']}, 在线: {status['online']}, 离线: {status['offline']}")
    for d in status["devices"]:
        print(f"  {d['id']}: {'✅' if d['online'] else '❌'} alarms={d['alarm_count']} {d['summary']}")

    print("\n=== 设备组列表 ===")
    print(json.dumps(list_device_groups(), ensure_ascii=False, indent=2))
