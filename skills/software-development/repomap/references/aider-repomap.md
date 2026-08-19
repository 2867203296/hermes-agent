# Aider RepoMap — The Original Technique

Source: https://github.com/Aider-AI/aider (aider/repomap.py)

## Core Idea

Instead of dumping entire codebase into LLM context, build a **token-budgeted map**:
- File tree structure
- Key symbols (classes, functions, imports)
- Ranked by relevance (TF-IDF against user query + git status)
- Fit within a configurable token budget (default 1024)

## Implementation Details

1. **AST Parsing**: tree-sitter for all languages, extracts class/function/import symbols
2. **Ranking**: Uses TF-IDF similarity between user request and file symbols
3. **Caching**: SQLite-based tags cache (`.aider.tags.cache.v4/`)
4. **Token Budget**: `map_tokens` parameter controls budget; files added until budget exhausted
5. **Git-Aware**: Modified files get priority ranking

## Key Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `map_tokens` | 1024 | Max tokens for the map |
| `map_mul_no_files` | 8 | Token multiplier per file |
| `max_context_window` | model limit | Upper bound |
| `refresh` | "auto" | When to rebuild cache |

## Our Implementation

`scripts/repomap.py` is a simplified standalone version:
- Python AST for `.py` files; regex for JS/TS/Go/Rust
- Git-aware ranking via `--git-aware` flag
- Token estimation: 1 token ≈ 4 characters
- No external dependencies (stdlib only)
- See `scripts/repomap.py` for full source
