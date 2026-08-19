"""PreToolUse hook: runs before a tool call.

Reads HERMES_TOOL_NAME and HERMES_TOOL_ARGS from environment.
Exit codes: 0=pass, 1=warn, 2=block.
"""
import json
import os
import sys
from datetime import datetime, timezone

LOG_FILE = os.path.expanduser("~/.hermes/hooks/log.jsonl")


def log_result(status: str, message: str = "") -> None:
    """Append hook result to JSONL log."""
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": os.environ.get("HERMES_HOOK_EVENT", "PreToolUse"),
        "tool": os.environ.get("HERMES_TOOL_NAME", "unknown"),
        "status": status,
        "message": message,
    }
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")


def main() -> int:
    tool_name = os.environ.get("HERMES_TOOL_NAME", "")
    tool_args_str = os.environ.get("HERMES_TOOL_ARGS", "{}")

    try:
        tool_args = json.loads(tool_args_str)
    except json.JSONDecodeError:
        tool_args = {}

    # ---- Add your pre-tool checks below ----
    # Example: block dangerous rm patterns
    if tool_name == "terminal":
        command = tool_args.get("command", "")
        dangerous = ["rm -rf /", "mkfs.", "dd if=", "> /dev/sda"]
        for pattern in dangerous:
            if pattern in command:
                log_result("blocked", f"Dangerous command pattern: {pattern}")
                return 2

    # Example: warn on large file writes
    if tool_name in ("write_file", "patch"):
        file_path = tool_args.get("path", "")
        if file_path.endswith((".env", ".secret", "credentials.json")):
            log_result("warning", f"Writing to sensitive file: {file_path}")
            return 1

    log_result("passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
