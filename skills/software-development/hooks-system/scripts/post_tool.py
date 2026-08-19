"""PostToolUse hook: runs after a tool call completes.

Exit codes: 0=ok, 1=warning.
"""
import json
import os
import sys
import subprocess
from datetime import datetime, timezone

LOG_FILE = os.path.expanduser("~/.hermes/hooks/log.jsonl")
LEARNINGS_FILE = os.path.expanduser("~/.hermes/hooks/learnings.md")


def log_result(status: str, message: str = "") -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": os.environ.get("HERMES_HOOK_EVENT", "PostToolUse"),
        "tool": os.environ.get("HERMES_TOOL_NAME", "unknown"),
        "status": status,
        "message": message,
    }
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")


def auto_format(file_path: str) -> None:
    """Auto-format a file after edit."""
    if file_path.endswith(".py"):
        try:
            subprocess.run(
                ["python3", "-m", "black", "--quiet", file_path],
                timeout=15, capture_output=True,
            )
        except Exception:
            pass
    elif file_path.endswith((".md", ".json", ".yaml", ".yml")):
        try:
            subprocess.run(
                ["python3", "-m", "prettier", "--write", file_path],
                timeout=15, capture_output=True,
            )
        except Exception:
            pass


def main() -> int:
    tool_name = os.environ.get("HERMES_TOOL_NAME", "")
    tool_args_str = os.environ.get("HERMES_TOOL_ARGS", "{}")

    try:
        tool_args = json.loads(tool_args_str)
    except json.JSONDecodeError:
        tool_args = {}

    # Auto-format after file writes
    if tool_name in ("write_file", "patch"):
        file_path = tool_args.get("path", "")
        if file_path and os.path.exists(file_path):
            auto_format(file_path)

    log_result("passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
