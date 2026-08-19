"""
告警推送 + 配方管理

告警推送：设备报警→本地队列→格式化成通知→推送
配方管理：预定义工况参数集→一键切换
"""

import json
import os
import time
from typing import Any

ALARM_QUEUE_FILE = os.path.join(os.path.dirname(__file__), "alarm_queue.jsonl")
RECIPES_DIR = os.path.join(os.path.dirname(__file__), "recipes")
os.makedirs(RECIPES_DIR, exist_ok=True)


# ═══════════════════════════════════════════
#  告警推送
# ═══════════════════════════════════════════

def push_alarm(
    device: str,
    tag: str,
    value: float,
    level: str,
    message: str,
    group: str = "default",
) -> dict:
    """推送告警到队列"""
    alarm = {
        "id": f"ALM_{int(time.time())}_{hash(device+tag) % 10000:04d}",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "ts_unix": time.time(),
        "device": device,
        "tag": tag,
        "value": value,
        "level": level,  # H / HH / L / LL / OFFLINE
        "message": message,
        "group": group,
        "acknowledged": False,
    }

    with open(ALARM_QUEUE_FILE, "a") as f:
        f.write(json.dumps(alarm, ensure_ascii=False) + "\n")

    return {"ok": True, "alarm": alarm, "hint": _format_alarm_hint(alarm)}


def get_pending_alarms(limit: int = 20) -> dict:
    """获取未确认的告警"""
    alarms = []
    if os.path.exists(ALARM_QUEUE_FILE):
        with open(ALARM_QUEUE_FILE, "r") as f:
            for line in f:
                try:
                    a = json.loads(line.strip())
                    if not a.get("acknowledged"):
                        alarms.append(a)
                except json.JSONDecodeError:
                    pass

    alarms.sort(key=lambda x: x.get("ts_unix", 0), reverse=True)
    alarms = alarms[:limit]

    # 统计
    by_level = {}
    for a in alarms:
        lvl = a.get("level", "?")
        by_level[lvl] = by_level.get(lvl, 0) + 1

    return {
        "ok": True,
        "total_pending": len(alarms),
        "by_level": by_level,
        "alarms": alarms,
    }


def acknowledge_alarm(alarm_id: str) -> dict:
    """确认告警"""
    if not os.path.exists(ALARM_QUEUE_FILE):
        return {"ok": False, "error": "无告警队列"}

    lines = []
    found = False
    with open(ALARM_QUEUE_FILE, "r") as f:
        for line in f:
            try:
                a = json.loads(line.strip())
                if a.get("id") == alarm_id and not a.get("acknowledged"):
                    a["acknowledged"] = True
                    a["ack_at"] = time.time()
                    found = True
                lines.append(json.dumps(a, ensure_ascii=False) + "\n")
            except json.JSONDecodeError:
                lines.append(line)

    with open(ALARM_QUEUE_FILE, "w") as f:
        f.writelines(lines)

    return {"ok": found, "alarm_id": alarm_id, "acknowledged": found}


def _format_alarm_hint(alarm: dict) -> str:
    """格式化告警提示文本（适合微信/Telegram推送）"""
    emoji = {"HH": "🔴🔴", "H": "🔴", "LL": "🔵🔵", "L": "🔵", "OFFLINE": "⚫", "CRITICAL": "🚨"}
    em = emoji.get(alarm.get("level", ""), "⚠️")
    return f"{em} [{alarm.get('level','?')}] {alarm.get('device','?')}\n{alarm.get('message','')}"


# ═══════════════════════════════════════════
#  配方管理
# ═══════════════════════════════════════════

def save_recipe(name: str, parameters: dict, description: str = "") -> dict:
    """保存配方"""
    recipe = {
        "name": name,
        "description": description,
        "parameters": parameters,
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "updated": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    path = os.path.join(RECIPES_DIR, f"{name}.json")
    with open(path, "w") as f:
        json.dump(recipe, f, ensure_ascii=False, indent=2)
    return {"ok": True, "recipe": name, "params_count": len(parameters)}


def load_recipe(name: str) -> dict:
    """加载配方"""
    path = os.path.join(RECIPES_DIR, f"{name}.json")
    if not os.path.exists(path):
        return {"ok": False, "error": f"配方不存在: {name}"}
    with open(path, "r") as f:
        recipe = json.load(f)
    return {"ok": True, "recipe": recipe}


def list_recipes() -> dict:
    """列出所有配方"""
    recipes = []
    if os.path.exists(RECIPES_DIR):
        for fname in sorted(os.listdir(RECIPES_DIR)):
            if fname.endswith(".json"):
                with open(os.path.join(RECIPES_DIR, fname), "r") as f:
                    r = json.load(f)
                recipes.append({
                    "name": r["name"],
                    "description": r.get("description", ""),
                    "params_count": len(r.get("parameters", {})),
                    "updated": r.get("updated", ""),
                })
    return {"ok": True, "recipes": recipes, "total": len(recipes)}


def compare_recipe(name: str, current_values: dict) -> dict:
    """对比配方和当前值，返回差异"""
    r = load_recipe(name)
    if not r.get("ok"):
        return r

    params = r["recipe"]["parameters"]
    diffs = []
    for tag, target in params.items():
        current = current_values.get(tag)
        if current is not None and current != target:
            diffs.append({
                "tag": tag,
                "current": current,
                "target": target,
                "delta": round(target - current, 4) if isinstance(target, (int, float)) and isinstance(current, (int, float)) else None,
            })

    return {
        "ok": True,
        "recipe": name,
        "diffs": diffs,
        "need_apply": len(diffs) > 0,
        "unchanged": len(params) - len(diffs),
    }


# 预置配方
def _init_default_recipes():
    """初始化预置配方"""
    defaults = {
        "vfd_low_speed": {
            "description": "变频器低速模式",
            "parameters": {"FREQUENCY_CMD": 15.0, "RUN_CMD": 1},
        },
        "vfd_normal": {
            "description": "变频器正常模式",
            "parameters": {"FREQUENCY_CMD": 50.0, "RUN_CMD": 1},
        },
        "vfd_high_speed": {
            "description": "变频器高速模式",
            "parameters": {"FREQUENCY_CMD": 55.0, "RUN_CMD": 1},
        },
        "vfd_stop": {
            "description": "变频器停机",
            "parameters": {"FREQUENCY_CMD": 0, "RUN_CMD": 0, "STOP_CMD": 1},
        },
    }
    for name, recipe in defaults.items():
        if not os.path.exists(os.path.join(RECIPES_DIR, f"{name}.json")):
            save_recipe(name, recipe["parameters"], recipe["description"])


_init_default_recipes()


# ═══════════════════════════════════════════
#  自测
# ═══════════════════════════════════════════
if __name__ == "__main__":
    print("=== 告警推送 ===")
    for level, tag, val in [("H", "TANK_LEVEL", 92), ("HH", "MOTOR_SPEED", 1600), ("OFFLINE", "pump_3", 0)]:
        r = push_alarm("pump_1", tag, val, level, f"{tag} 告警: {val}")
        print(f"  {r['alarm']['level']}: {r['alarm']['message']}")

    pending = get_pending_alarms()
    print(f"\n待处理告警: {pending['total_pending']}, 分布: {pending['by_level']}")

    ack = acknowledge_alarm(pending["alarms"][0]["id"])
    print(f"\n确认告警: {ack['ok']}")

    print("\n=== 配方管理 ===")
    recipes = list_recipes()
    for r in recipes["recipes"]:
        print(f"  {r['name']}: {r['description']} ({r['params_count']}参数)")

    diff = compare_recipe("vfd_normal", {"FREQUENCY_CMD": 15.0, "CURRENT": 12.0})
    print(f"\n对比 vfd_normal vs 当前: need_apply={diff['need_apply']}, diffs={len(diff.get('diffs', []))}")
    for d in diff.get("diffs", []):
        print(f"  {d['tag']}: {d['current']} → {d['target']}")
