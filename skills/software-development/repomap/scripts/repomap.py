#!/usr/bin/env python
"""Build a token-budgeted codebase map for LLM context injection.

Inspired by Aider's RepoMap. Walks a project tree, extracts key symbols,
ranks by relevance, and outputs a Markdown map within a token budget.

Usage:
    python repomap.py /path/to/project --max-tokens 1024
    python repomap.py /path/to/project --git-aware -o repomap.md
"""

import argparse
import ast
import os
import re
import subprocess
import sys
from pathlib import Path

# ---- Token estimation ----
# Rough: 1 token ≈ 4 chars for code/English
CHARS_PER_TOKEN = 4

# File patterns to always skip
SKIP_PATTERNS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    ".idea", ".vscode", "dist", "build", ".next", ".cache",
    "*.pyc", "*.pyo", "*.so", "*.dll", "*.exe", "*.bin",
    "*.jpg", "*.png", "*.gif", "*.ico", "*.svg",
    "*.zip", "*.tar", "*.gz", "*.7z",
    "*.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
}

# Extensions to analyze
CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java",
    ".c", ".cpp", ".h", ".hpp", ".rb", ".php", ".swift", ".kt",
    ".scala", ".cs", ".vue", ".svelte", ".sql", ".sh", ".bash",
}

# Config files worth noting (no symbols to extract)
CONFIG_EXTENSIONS = {
    ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".env",
    ".md", ".txt", ".rst",
}

SYMBOL_PATTERNS = {
    "python": [
        (r"^class\s+(\w+)", "class"),
        (r"^def\s+(\w+)", "func"),
        (r"^async def\s+(\w+)", "async_func"),
    ],
    "javascript": [
        (r"(?:export\s+)?(?:async\s+)?function\s+(\w+)", "func"),
        (r"(?:export\s+)?class\s+(\w+)", "class"),
        (r"(?:export\s+)?const\s+(\w+)\s*=", "const"),
        (r"(?:export\s+)?(?:async\s+)?(\w+)\s*=\s*(?:async\s+)?\([^)]*\)\s*=>", "arrow"),
    ],
    "typescript": [
        (r"(?:export\s+)?(?:async\s+)?function\s+(\w+)", "func"),
        (r"(?:export\s+)?class\s+(\w+)", "class"),
        (r"(?:export\s+)?interface\s+(\w+)", "interface"),
        (r"(?:export\s+)?type\s+(\w+)", "type"),
        (r"(?:export\s+)?const\s+(\w+)\s*[=:]", "const"),
    ],
    "go": [
        (r"^func\s+(?:\([^)]*\)\s+)?(\w+)", "func"),
        (r"^type\s+(\w+)\s+struct", "struct"),
        (r"^type\s+(\w+)\s+interface", "interface"),
    ],
    "rust": [
        (r"^(?:pub\s+)?fn\s+(\w+)", "func"),
        (r"^(?:pub\s+)?struct\s+(\w+)", "struct"),
        (r"^(?:pub\s+)?enum\s+(\w+)", "enum"),
        (r"^(?:pub\s+)?trait\s+(\w+)", "trait"),
        (r"^(?:pub\s+)?impl\s+", "impl"),
    ],
}


def get_lang(ext: str) -> str:
    """Map file extension to language name for symbol extraction."""
    mapping = {
        ".py": "python",
        ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript",
        ".ts": "typescript", ".tsx": "typescript",
        ".go": "go",
        ".rs": "rust",
        ".java": "java", ".kt": "java", ".scala": "java",
        ".c": "c", ".cpp": "c", ".h": "c", ".hpp": "c",
        ".rb": "ruby", ".php": "php", ".swift": "swift", ".cs": "csharp",
    }
    return mapping.get(ext, "")


def should_skip(name: str, root: Path) -> bool:
    """Check if a file/directory should be skipped."""
    for pattern in SKIP_PATTERNS:
        if pattern.startswith("*"):
            if name.endswith(pattern[1:]):
                return True
        elif name == pattern:
            return True
    if name.startswith(".") and name not in (".env", ".gitignore"):
        return True
    return False


def estimate_tokens(text: str) -> int:
    """Rough token count estimation."""
    return max(1, len(text) // CHARS_PER_TOKEN)


def get_git_modified(root: Path) -> set:
    """Get set of files modified in git (staged + unstaged)."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "diff", "--name-only", "HEAD"],
            capture_output=True, text=True, timeout=5,
        )
        staged = subprocess.run(
            ["git", "-C", str(root), "diff", "--name-only", "--cached"],
            capture_output=True, text=True, timeout=5,
        )
        untracked = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard"],
            capture_output=True, text=True, timeout=5,
        )
        modified = set()
        for r in (result, staged, untracked):
            if r.returncode == 0:
                modified.update(r.stdout.strip().split("\n"))
        return {f for f in modified if f}
    except Exception:
        return set()


def extract_python_symbols(filepath: Path) -> list:
    """Use AST to extract classes and functions from Python files."""
    symbols = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            source = f.read()
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                symbols.append(("class", node.name, node.lineno))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
                symbols.append(("func", f"{prefix}def {node.name}", node.lineno))
    except (SyntaxError, UnicodeDecodeError, OSError):
        pass
    return symbols


def extract_symbols_regex(filepath: Path, lang: str) -> list:
    """Extract symbols using regex patterns for non-Python languages."""
    symbols = []
    patterns = SYMBOL_PATTERNS.get(lang, [])
    if not patterns:
        return symbols
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for lineno, line in enumerate(f, 1):
                for pattern, kind in patterns:
                    match = re.match(pattern, line.strip())
                    if match:
                        symbols.append((kind, match.group(1), lineno))
    except (UnicodeDecodeError, OSError):
        pass
    return symbols


def extract_imports_python(filepath: Path) -> list:
    """Extract top-level imports from Python files."""
    imports = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            source = f.read()
        tree = ast.parse(source)
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(f"import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names = ", ".join(a.name for a in node.names)
                    imports.append(f"from {node.module} import {names}")
    except (SyntaxError, UnicodeDecodeError, OSError):
        pass
    return imports


def walk_project(root: Path, git_aware: bool = False) -> dict:
    """Walk project and collect file info with symbols."""
    modified = get_git_modified(root) if git_aware else set()
    files = {}

    for dirpath, dirnames, filenames in os.walk(root):
        # Filter directories in-place
        dirnames[:] = [d for d in dirnames if not should_skip(d, root)]

        rel_dir = Path(dirpath).relative_to(root)
        for filename in filenames:
            if should_skip(filename, root):
                continue

            filepath = Path(dirpath) / filename
            ext = filepath.suffix.lower()
            rel_path = str(rel_dir / filename) if str(rel_dir) != "." else filename

            if ext in CODE_EXTENSIONS:
                lang = get_lang(ext)
                if lang == "python":
                    symbols = extract_python_symbols(filepath)
                    imports = extract_imports_python(filepath)
                else:
                    symbols = extract_symbols_regex(filepath, lang)
                    imports = []

                rank = 0
                if git_aware and rel_path in modified:
                    rank = 2  # modified = highest priority
                elif symbols:
                    rank = 1  # has symbols = normal priority

                files[rel_path] = {
                    "ext": ext,
                    "lang": lang,
                    "symbols": symbols,
                    "imports": imports,
                    "size": filepath.stat().st_size,
                    "rank": rank,
                }

            elif ext in CONFIG_EXTENSIONS:
                files[rel_path] = {
                    "ext": ext,
                    "lang": "",
                    "symbols": [],
                    "imports": [],
                    "size": filepath.stat().st_size,
                    "rank": 1,
                }

    return files


def build_map(files: dict, max_tokens: int = 1024) -> str:
    """Build a Markdown map within the token budget."""
    # Sort: rank desc, then file size desc (big files tend to be more important)
    sorted_files = sorted(
        files.items(),
        key=lambda x: (x[1]["rank"], x[1]["size"]),
        reverse=True,
    )

    lines = []
    lines.append("# Project Map\n")
    tokens_used = estimate_tokens("\n".join(lines))

    # Build directory tree
    dirs_seen = set()
    for rel_path, _ in sorted_files:
        parts = rel_path.split("/")
        for i in range(len(parts) - 1):
            prefix = "/".join(parts[: i + 1])
            if prefix not in dirs_seen:
                dirs_seen.add(prefix)
                line = f"{'  ' * i}📁 {parts[i]}/"
                lines.append(line)
                tokens_used += estimate_tokens(line + "\n")

    lines.append("")

    # Add files within budget
    for rel_path, info in sorted_files:
        ext = info["ext"]
        symbols = info["symbols"]
        rank = info["rank"]

        # Build file entry
        marker = "●" if rank == 2 else "○"
        entry = f"{marker} {rel_path}"

        if symbols:
            # Group symbols by kind
            kinds = {}
            for kind, name, lineno in symbols:
                kinds.setdefault(kind, []).append(f"{name}:{lineno}")

            symbol_strs = []
            for kind, items in kinds.items():
                if len(items) <= 5:
                    symbol_strs.append(f"{kind}: {', '.join(items)}")
                else:
                    symbol_strs.append(f"{kind}: {', '.join(items[:5])} ... ({len(items)} total)")

            entry += f"  [{', '.join(symbol_strs)}]"
        elif ext in CONFIG_EXTENSIONS:
            entry += f"  [config:{ext}]"

        entry_tokens = estimate_tokens(entry + "\n")
        if tokens_used + entry_tokens > max_tokens:
            remaining = len(sorted_files) - list(dict(sorted_files).keys()).index(rel_path) - 1
            if remaining > 0:
                lines.append(f"\n... {remaining} more files (token budget reached)")
            break

        lines.append(entry)
        tokens_used += entry_tokens

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Build token-budgeted codebase map")
    parser.add_argument("project", type=str, help="Project root directory")
    parser.add_argument("--max-tokens", type=int, default=1024, help="Token budget (default: 1024)")
    parser.add_argument("--git-aware", action="store_true", help="Prioritize git-modified files")
    parser.add_argument("-o", "--output", type=str, help="Output file (default: stdout)")
    args = parser.parse_args()

    root = Path(args.project).resolve()
    if not root.is_dir():
        print(f"Error: {args.project} is not a directory", file=sys.stderr)
        sys.exit(1)

    files = walk_project(root, git_aware=args.git_aware)
    map_text = build_map(files, max_tokens=args.max_tokens)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(map_text)
        print(f"Map written to {args.output} ({estimate_tokens(map_text)} est. tokens, {len(files)} files scanned)")
    else:
        print(map_text)


if __name__ == "__main__":
    main()
