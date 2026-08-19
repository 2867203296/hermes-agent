---
name: repomap
description: "Build a token-budgeted codebase map for LLM context injection. Inspired by Aider's RepoMap."
version: 1.0.0
triggers:
  - repomap
  - "repo map"
  - "codebase map"
  - "map project"
  - "项目地图"
  - "代码地图"
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
---

# RepoMap — Token-Budgeted Codebase Map

Builds a structured map of a codebase, fitting within a token budget. LLM sees the map first, then requests specific files as needed — instead of dumping everything.

## Usage

```bash
# Build map for a project
python repomap.py /path/to/project --max-tokens 1024

# With git-aware ranking (modified files first)
python repomap.py /path/to/project --git-aware

# Output to file for injection
python repomap.py /path/to/project -o repomap.md
```

## How It Works

1. Walk project tree, filter by gitignore/exclude patterns
2. For each source file, extract key symbols (classes, functions, imports)
3. Rank files: git-modified > recently-changed > rest
4. Fill token budget: start with top-ranked, add until budget exhausted
5. Output Markdown map

## Integration with Hermes

Load this skill before starting work in a project. The agent will build a repomap and use it for context-aware operations instead of reading every file.

Run with: `python D:/Hermes/skills/software-development/repomap/scripts/repomap.py <project-dir> --git-aware`

## Token Optimization Tips (from ECC ⭐222k)

- **mgrep over grep**: ~50% token reduction on code search. `npm i -g mgrep`
- **Modular codebase**: Files in hundreds of lines, not thousands → better maps
- **Replace MCP with CLI+skills**: GitHub MCP eats context; `gh` CLI wrapper skills use 10x fewer tokens
- **Dynamic prompt injection**: `hermes --system-prompt "$(cat memory.md)"` for surgical context loading per task type

See `scripts/repomap.py` for the implementation.

## References

- `references/repomap-pattern.md` — Token-budgeted context injection pattern overview
See `references/aider-repomap.md` for the original Aider technique.
