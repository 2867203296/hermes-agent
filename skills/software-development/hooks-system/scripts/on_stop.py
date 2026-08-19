"""Stop hook: runs at session end.

Persists session summary to learnings file.
"""
import json
import os
import sys
from datetime import datetime, timezone

LOG_FILE = os.path.expanduser("~/.hermes/hooks/log.jsonl")
LEARNINGS_FILE = os.path.expanduser("~/.hermes/hooks/learnings.md")


def log_result(status: str, message: str = "") -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": "Stop",
        "status": status,
        "message": message,
    }
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")


def save_session_summary() -> None:
    """Save a brief session summary to learnings."""
    session_id = os.environ.get("HERMES_SESSION_ID", "unknown")
    cwd = os.environ.get("HERMES_CWD", os.getcwd())

    summary = (
        f"\n## Session {session_id}\n"
        f"- Ended: {datetime.now(timezone.utc).isoformat()}\n"
        f"- Working directory: {cwd}\n"
        f"\n"
    )

    os.makedirs(os.path.dirname(LEARNINGS_FILE), exist_ok=True)
    with open(LEARNINGS_FILE, "a") as f:
        f.write(summary)


def main() -> int:
    save_session_summary()
    log_result("passed", "Session summary saved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
