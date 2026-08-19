# RepoMap: Token-Budgeted Context Injection

Inspired by Aider's RepoMap. Instead of reading entire files into the LLM context
(massive token waste), build a structured "map" within a fixed token budget.

## The Core Insight

```
❌ Old: read_file entire codebase → 50,000 tokens burned before first prompt
✅ New: repomap (1024 tokens) → LLM sees structure → read_file only what's needed
```

Context savings: 80-95% for large codebases.

## How It Works

1. **Walk project tree** → skip .git, node_modules, __pycache__, etc.
2. **Extract symbols** → Python: AST (classes, functions, imports). Others: regex.
3. **Rank by relevance** → git-modified files first, then by size (big = important).
4. **Fill token budget** → start top-ranked, add until budget exhausted.
5. **Output Markdown** → file paths + symbols in brackets.

## Output Format

```
# Project Map

● src/auth/login.py  [class: LoginHandler:42, AuthService:89, func: def validate:120, def authenticate:156, async def refresh:200]
○ src/models/user.py  [class: User:15, func: def create:45, def find_by_email:78]
○ config/settings.yaml  [config:.yaml]

... 47 more files (token budget reached)
```

- ● = git-modified (highest priority)
- ○ = normal file
- Token budget reached → remaining files summarized as count

## Integration

Run at session start, inject output into context. LLM sees the map first,
requests specific files via read_file only when needed.

```bash
python repomap.py . --git-aware --max-tokens 1024
```
