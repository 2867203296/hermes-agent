"""
写安全引擎 — 对标西门子 tia-portal-mcp 的三步确认机制

preview → 返回 safetyToken → 用户审查 → confirm(token) → 执行

防止误写、越权写、批量误操作。
"""

import json
import hashlib
import time
from typing import Any

# 待确认写操作池（token → 操作详情）
_pending_writes: dict[str, dict] = {}
TOKEN_TIMEOUT = 300  # 5分钟超时


def preview_write(operations: list[dict], device_name: str = "default") -> dict:
    """
    预览写操作，返回 safetyToken。
    必须用 confirm_write(token) 确认后才真正执行。

    operations 格式: [
        {"address": "40001", "value": 50.0, "tag": "FREQUENCY_CMD", "type": "holding_register"},
        ...
    ]
    """
    state_hash = hashlib.md5(
        json.dumps(operations, sort_keys=True).encode()
    ).hexdigest()[:8]

    token = f"write_{device_name}_{state_hash}_{int(time.time())}"

    _pending_writes[token] = {
        "device": device_name,
        "operations": operations,
        "state_hash": state_hash,
        "created_at": time.time(),
        "status": "pending",
    }

    # 清理过期 token
    _cleanup_expired()

    # 分析操作风险
    risk = _assess_risk(operations)

    return {
        "ok": True,
        "safety_token": token,
        "device": device_name,
        "operation_count": len(operations),
        "risk": risk,
        "operations_preview": [
            {
                "address": op["address"],
                "tag": op.get("tag", "?"),
                "value": op["value"],
                "type": op.get("type", "?"),
                "rw": op.get("rw", "?"),
            }
            for op in operations
        ],
        "hint": f"请审查以上 {len(operations)} 个写操作，确认后调用 confirm_write('{token}')",
    }


def confirm_write(token: str) -> dict:
    """确认执行待写操作"""
    entry = _pending_writes.get(token)
    if not entry:
        return {"ok": False, "error": "safetyToken 无效或已过期"}

    if time.time() - entry["created_at"] > TOKEN_TIMEOUT:
        del _pending_writes[token]
        return {"ok": False, "error": "safetyToken 已过期（5分钟超时）"}

    if entry["status"] != "pending":
        return {"ok": False, "error": f"safetyToken 已被使用（状态: {entry['status']}）"}

    # 验证操作列表未被篡改
    current_hash = hashlib.md5(
        json.dumps(entry["operations"], sort_keys=True).encode()
    ).hexdigest()[:8]
    if current_hash != entry["state_hash"]:
        return {"ok": False, "error": "操作列表已变更，请重新预览"}

    # 标记已确认
    entry["status"] = "confirmed"
    entry["confirmed_at"] = time.time()

    return {
        "ok": True,
        "token": token,
        "device": entry["device"],
        "operations_confirmed": entry["operations"],
        "hint": "写操作已确认，请执行实际写入",
    }


def reject_write(token: str) -> dict:
    """拒绝写操作"""
    entry = _pending_writes.get(token)
    if not entry:
        return {"ok": False, "error": "safetyToken 无效"}
    entry["status"] = "rejected"
    return {"ok": True, "token": token, "status": "rejected"}


def _assess_risk(operations: list[dict]) -> dict:
    """评估操作风险等级"""
    risk = {"level": "low", "warnings": []}

    if len(operations) > 5:
        risk["level"] = "medium"
        risk["warnings"].append("批量操作 >5 条")

    for op in operations:
        if op.get("rw") == "r":
            risk["level"] = "high"
            risk["warnings"].append(f"尝试写入只读地址 {op.get('address')}")
        if op.get("tag", "").startswith(("EMERGENCY", "ESTOP", "SAFETY")):
            risk["level"] = "critical"
            risk["warnings"].append(f"涉及安全信号: {op.get('tag')}")

    return risk


def _cleanup_expired():
    """清理过期 token"""
    now = time.time()
    expired = [t for t, e in _pending_writes.items() if now - e["created_at"] > TOKEN_TIMEOUT]
    for t in expired:
        del _pending_writes[t]


# ═══════════════════════════════════════════
#  审计日志
# ═══════════════════════════════════════════

import os
AUDIT_DIR = os.path.join(os.path.dirname(__file__), "audit_logs")
os.makedirs(AUDIT_DIR, exist_ok=True)


def log_write_audit(token: str, result: dict):
    """记录写入审计日志"""
    entry = _pending_writes.get(token, {})
    log_entry = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "token": token,
        "device": entry.get("device", "?"),
        "operations": entry.get("operations", []),
        "result": result.get("ok"),
        "error": result.get("error", ""),
    }
    log_file = os.path.join(AUDIT_DIR, f"write_audit_{time.strftime('%Y%m%d')}.jsonl")
    with open(log_file, "a") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")


# ═══════════════════════════════════════════
#  自测
# ═══════════════════════════════════════════
if __name__ == "__main__":
    ops = [
        {"address": "40001", "value": 50.0, "tag": "FREQUENCY_CMD", "type": "holding_register", "rw": "rw"},
        {"address": "00001", "value": 1, "tag": "RUN_CMD", "type": "coil", "rw": "rw"},
    ]

    preview = preview_write(ops, "vfd_1")
    print("=== Preview ===")
    print(f"Token: {preview['safety_token']}")
    print(f"Risk: {preview['risk']['level']}")
    for op in preview["operations_preview"]:
        print(f"  {op['tag']} = {op['value']}")

    print("\n=== Confirm ===")
    confirm = confirm_write(preview["safety_token"])
    print(f"Confirmed: {confirm['ok']}")

    print("\n=== Double confirm (replay attack) ===")
    confirm2 = confirm_write(preview["safety_token"])
    print(f"Blocked: {not confirm2['ok']} — {confirm2['error']}")

    log_write_audit(preview["safety_token"], confirm)
    print(f"\n=== Audit logged to audit_logs/ ===")
