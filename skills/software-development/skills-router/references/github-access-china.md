# GitHub Access from China

## Network Status (2026-06-28)

| Endpoint | Status | Notes |
|----------|--------|-------|
| `api.github.com` | ✅ 200 | Works for search, repo info, content listing |
| `raw.githubusercontent.com` | ✅ 200 | Works for single files (READMEd, source files) |
| `github.com:443` (git clone) | ⚠️ intermittent | Often times out for large repos |
| `ghfast.top` mirror | ⚠️ unstable | Works for <2MB, connection reset on larger |
| `gh-proxy.com` | ❌ | Also unreliable |

## Reliable Pattern

**For reading files**: Use `raw.githubusercontent.com` directly.
```bash
curl -sL "https://raw.githubusercontent.com/OWNER/REPO/main/path/to/file.md"
```

**For listing repo contents**: Use GitHub API.
```bash
curl -s "https://api.github.com/repos/OWNER/REPO/contents/PATH" | grep '"name"'
```

**For cloning**: Avoid when possible. If needed:
- Small repos (<5MB): try direct `git clone` with `--depth 1`
- Medium repos: try `ghfast.top` mirror zip
- Large repos: fetch only needed files via raw/API

## Anti-patterns
- Don't use `ghfast.top` for files >2MB (connection reset at ~60% reliably)
- Don't attempt `git clone` without timeout protection
- Don't chain multiple mirrors on failure — pick one and stick with it

## Example: Researching a repo without cloning
```bash
# 1. List top-level
curl -s "https://api.github.com/repos/OWNER/REPO/contents/" | grep '"name"'

# 2. List subdirectory
curl -s "https://api.github.com/repos/OWNER/REPO/contents/skills" | grep '"name"'

# 3. Read specific file
curl -sL "https://raw.githubusercontent.com/OWNER/REPO/main/SKILL.md"

# 4. Batch fetch multiple files
for f in skill1 skill2 skill3; do
  curl -sL "https://raw.githubusercontent.com/OWNER/REPO/main/skills/$f/SKILL.md" -o "$f.md"
done
```
