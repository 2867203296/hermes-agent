"""UserPromptSubmit hook: runs before user message is processed.

Can inject rules, block sensitive patterns, or add context.
Exit codes: 0=pass, 1=warn, 2=block+replace.
"""
import json
import os
import sys
from datetime import datetime, timezone

LOG_FILE = os.path.expanduser("~/.hermes/hooks/log.jsonl")


def log_result(status: str, message: str = "") -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": "UserPromptSubmit",
        "status": status,
        "message": message,
    }
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")


def main() -> int:
    # Example: check for blocked patterns in user input
    # (user message would come from stdin in a real implementation)
    log_result("passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
