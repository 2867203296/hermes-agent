"""
诊断与告警引擎 — 对标西门子 DiagnosticBuffer + Alarms

功能：
- 数据趋势记录（环形缓冲区）
- 告警阈值检测
- 故障诊断建议
"""

import json
import os
import time
from collections import deque
from typing import Any

TRENDS_DIR = os.path.join(os.path.dirname(__file__), "trend_data")
os.makedirs(TRENDS_DIR, exist_ok=True)

# 每个 tag 保留最近 1000 条记录
MAX_TREND_POINTS = 1000
_trend_buffers: dict[str, deque] = {}


def log_data_point(tag: str, value: float, timestamp: float = None) -> dict:
    """记录数据点到趋势缓冲区"""
    if timestamp is None:
        timestamp = time.time()
    if tag not in _trend_buffers:
        _trend_buffers[tag] = deque(maxlen=MAX_TREND_POINTS)
    _trend_buffers[tag].append({"ts": timestamp, "value": value})
    # 持久化（每 50 个点写一次）
    if len(_trend_buffers[tag]) % 50 == 0:
        _persist_trends()
    return {"ok": True, "tag": tag, "points": len(_trend_buffers[tag])}


def get_trend(tag: str, window_seconds: float = 300) -> dict:
    """获取趋势数据"""
    if tag not in _trend_buffers:
        # 尝试从文件加载
        _load_trends()
    buf = _trend_buffers.get(tag, deque())
    if not buf:
        return {"ok": True, "tag": tag, "points": [], "window_s": window_seconds}

    now = time.time()
    cutoff = now - window_seconds
    recent = [p for p in buf if p["ts"] >= cutoff]

    if not recent:
        return {"ok": True, "tag": tag, "points": [], "window_s": window_seconds}

    values = [p["value"] for p in recent]
    result = {
        "ok": True,
        "tag": tag,
        "window_s": window_seconds,
        "point_count": len(recent),
        "current": values[-1],
        "min": min(values),
        "max": max(values),
        "avg": round(sum(values) / len(values), 3),
        "trend": "上升" if len(values) > 1 and values[-1] > values[0] else "下降" if values[-1] < values[0] else "稳定",
    }

    # 添加关键采样点
    if len(recent) > 10:
        result["samples"] = [{"ts": p["ts"], "value": p["value"]} for p in recent[::max(1, len(recent) // 10)]]
    else:
        result["samples"] = recent

    return result


def check_alarm(tag: str, value: float, low: float = None, high: float = None, lowlow: float = None, highhigh: float = None) -> dict:
    """告警阈值检测"""
    alarms = []

    if highhigh is not None and value > highhigh:
        alarms.append({"level": "HH", "message": f"{tag} 高高报: {value} > {highhigh}", "severity": "critical"})
    elif high is not None and value > high:
        alarms.append({"level": "H", "message": f"{tag} 高报: {value} > {high}", "severity": "warning"})
    if lowlow is not None and value < lowlow:
        alarms.append({"level": "LL", "message": f"{tag} 低低报: {value} < {lowlow}", "severity": "critical"})
    elif low is not None and value < low:
        alarms.append({"level": "L", "message": f"{tag} 低报: {value} < {low}", "severity": "warning"})

    return {
        "ok": True,
        "tag": tag,
        "value": value,
        "alarms": alarms,
        "active": len(alarms) > 0,
    }


def diagnostic_check(profile_name: str, values: dict[str, float]) -> dict:
    """综合诊断检查"""
    from tag_engine import load_profile
    profile = load_profile(profile_name)
    if not profile:
        return {"ok": False, "error": f"未知设备: {profile_name}"}

    diagnosis = {
        "ok": True,
        "device": profile_name,
        "type": profile.get("type", "?"),
        "alarms": [],
        "status": "OK",
        "suggestions": [],
    }

    registers = profile.get("registers", {})

    for addr_str, reg_info in registers.items():
        tag = reg_info.get("tag", addr_str)
        if tag not in values:
            continue
        value = values[tag]

        # 告警阈值
        if "alarm_high" in reg_info or "alarm_low" in reg_info:
            alarm_result = check_alarm(
                tag, value,
                low=reg_info.get("alarm_low"),
                high=reg_info.get("alarm_high"),
                lowlow=reg_info.get("alarm_lowlow"),
                highhigh=reg_info.get("alarm_highhigh"),
            )
            diagnosis["alarms"].extend(alarm_result["alarms"])

    # 诊断建议
    if diagnosis["alarms"]:
        diagnosis["status"] = "ALARM"
        for alarm in diagnosis["alarms"]:
            if alarm["severity"] == "critical":
                diagnosis["status"] = "FAULT"
                diagnosis["suggestions"].append(f"紧急: {alarm['message']}，建议立即停机检查")
            else:
                diagnosis["suggestions"].append(f"注意: {alarm['message']}，建议巡检确认")

    if not diagnosis["alarms"]:
        diagnosis["suggestions"].append("设备运行正常，无需干预")

    return diagnosis


def _persist_trends():
    """持久化趋势数据到文件"""
    data = {}
    for tag, buf in _trend_buffers.items():
        if buf:
            data[tag] = list(buf)[-100:]  # 只保存最近 100 个点
    path = os.path.join(TRENDS_DIR, "trends.json")
    with open(path, "w") as f:
        json.dump(data, f, ensure_ascii=False)


def _load_trends():
    """从文件加载趋势数据"""
    path = os.path.join(TRENDS_DIR, "trends.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            data = json.load(f)
        for tag, points in data.items():
            _trend_buffers[tag] = deque(points, maxlen=MAX_TREND_POINTS)


# ═══════════════════════════════════════════
#  自测
# ═══════════════════════════════════════════
if __name__ == "__main__":
    # 模拟 VFD 数据
    import random

    print("=== 趋势记录 ===")
    for i in range(10):
        log_data_point("FREQUENCY_FB", 45.0 + random.uniform(-0.5, 0.5), time.time() - (10 - i) * 5)

    trend = get_trend("FREQUENCY_FB")
    print(f"  当前: {trend['current']}, 平均: {trend['avg']}, 趋势: {trend['trend']}")

    print("\n=== 告警检测 ===")
    alarm = check_alarm("TANK_LEVEL", 95, low=10, high=90, lowlow=5, highhigh=98)
    print(f"  值95: 高报={alarm['active']}, alarms={len(alarm['alarms'])}")
    for a in alarm["alarms"]:
        print(f"    [{a['level']}] {a['message']}")

    print("\n=== 综合诊断 ===")
    diag = diagnostic_check("generic_vfd", {
        "FREQUENCY_CMD": 50,
        "FREQUENCY_FB": 49.8,
        "CURRENT": 12.5,
        "STATUS": 1,
    })
    print(f"  状态: {diag['status']}")
    for s in diag["suggestions"]:
        print(f"  → {s}")
