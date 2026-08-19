"""PostToolUse hook: auto-track skill/tool usage for knowledge graph dashboard.

Reads HERMES_TOOL_NAME and HERMES_TOOL_ARGS from environment,
maps tools to skill names, and calls track.py to update session-state.json.
The dashboard polls session-state.json every 5 seconds.

Installation:
  1. Copy this file to D:\Hermes\hooks\post_track.py
  2. Copy hooks.json to D:\Hermes\hooks\hooks.json
  3. Configure in Hermes: hermes config set hooks_auto_accept true
  4. Load hooks-system skill at session start

Limitation:
  Hermes does not have native PostToolUse runtime triggering.
  This script is called manually or via batch tracking at end of response turns.
  For true automation, Hermes core would need hook invocation support.

Exit codes: 0=ok, 1=tracking failed (non-blocking).
"""
import json
import os
import subprocess
import sys

TRACK_PY = r"D:\Hermes\knowledge-base\技能图谱\track.py"
PYTHON = r"D:\Hermes\hermes-agent\.venv\Scripts\python.exe"

# Domain guessing for skill_view
DOMAIN_MAP = {
    "01-开发流水线": [
        "test-driven-development", "systematic-debugging", "plan", "spike",
        "simplify-code", "repomap", "superpowers-workflow", "codegraph-index",
        "webhook-subscriptions", "github-workflow", "codebase-inspection",
        "requesting-code-review", "node-inspect-debugger", "python-debugpy",
        "self-learning", "hermes-agent-skill-authoring", "hermes-windows-migration",
    ],
    "02-智能体基础设施": [
        "hermes-agent", "claude-code", "codex", "opencode", "native-mcp",
        "mcp-gateway", "agent-orchestration", "iterative-retrieval",
        "verification-loop", "skills-router", "hooks-system", "concise-output",
        "agent-doctrine", "agent-eval", "token-budget-advisor", "context-budget",
        "skill_manage",
    ],
    "03-知识与记忆": [
        "knowledge-base", "obsidian", "auto-memory", "hermes-cognee",
        "continuous-learning-v2", "strategic-compact", "prompt-optimizer",
    ],
    "04-创意与设计": [
        "architecture-diagram", "ascii-art", "p5js", "excalidraw", "comfyui",
        "claude-design", "songwriting-and-ai-music", "heartmula", "humanizer",
        "manim-video", "pretext", "baoyu-infographic", "sketch", "design-md",
        "popular-web-designs", "touchdesigner-mcp", "ascii-video",
    ],
    "05-数据与研究": [
        "arxiv", "huggingface-hub", "jupyter-live-kernel", "youtube-content",
        "blogwatcher", "polymarket", "llama-cpp", "segment-anything-model",
        "weights-and-biases", "audiocraft", "vllm", "lm-evaluation-harness",
        "research-paper-writing", "llm-wiki", "songsee", "gif-search",
    ],
    "06-效率与通信": [
        "notion", "security", "computer-use", "godmode", "dogfood",
        "google-workspace", "powerpoint", "airtable", "teams-meeting-pipeline",
        "ocr-and-documents", "nano-pdf", "himalaya", "maps", "petdex",
        "pokemon-player", "minecraft-modpack-server", "openhue", "yuanbao",
        "xurl", "imessage", "findmy",
    ],
}


def guess_domain(skill_name: str) -> str:
    for domain, skills in DOMAIN_MAP.items():
        if skill_name in skills:
            return domain
    return "02-智能体基础设施"  # default


def track_skill(name: str, domain: str) -> bool:
    try:
        r = subprocess.run(
            [PYTHON, TRACK_PY, "skill", name, domain],
            timeout=5, capture_output=True, text=True,
            cwd=os.path.dirname(TRACK_PY),
        )
        return r.returncode == 0
    except Exception:
        return False


def track_tool(name: str, target: str) -> bool:
    try:
        r = subprocess.run(
            [PYTHON, TRACK_PY, "tool", name, target],
            timeout=5, capture_output=True, text=True,
            cwd=os.path.dirname(TRACK_PY),
        )
        return r.returncode == 0
    except Exception:
        return False


def main() -> int:
    tool_name = os.environ.get("HERMES_TOOL_NAME", "")
    tool_args_str = os.environ.get("HERMES_TOOL_ARGS", "{}")

    try:
        tool_args = json.loads(tool_args_str)
    except json.JSONDecodeError:
        tool_args = {}

    if tool_name == "skill_view":
        skill_name = tool_args.get("name", "")
        if skill_name:
            track_skill(skill_name, guess_domain(skill_name))

    elif tool_name == "skill_manage":
        track_skill("skill_manage", "02-智能体基础设施")

    elif tool_name == "write_file":
        path = tool_args.get("path", "")
        target = os.path.basename(path) if path else "unknown"
        track_tool("write_file", target)

    elif tool_name == "patch":
        path = tool_args.get("path", "")
        target = os.path.basename(path) if path else "unknown"
        track_tool("patch", target)

    elif tool_name == "terminal":
        cmd = tool_args.get("command", "")
        if "track.py" not in cmd:
            target = cmd[:40] + "..." if len(cmd) > 40 else cmd
            track_tool("terminal", target)

    elif tool_name in (
        "read_file", "search_files", "web_search", "web_extract",
        "delegate_task", "execute_code", "memory", "vision_analyze",
        "text_to_speech", "session_search", "cronjob", "clarify",
        "process", "todo",
    ):
        target = str(
            tool_args.get(
                "question",
                tool_args.get("query", tool_args.get("pattern", "")),
            )
        )[:30]
        track_tool(tool_name, target)

    return 0


if __name__ == "__main__":
    sys.exit(main())
