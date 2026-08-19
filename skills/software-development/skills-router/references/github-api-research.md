# GitHub API Research Pattern

> When `git clone` fails due to network restrictions (China), use API + raw file fetch instead.

## Reliable Access Pattern

```
1. Search:  curl -s "https://api.github.com/search/repositories?q=..." 
2. Enumerate: curl -s "https://api.github.com/repos/{owner}/{repo}/contents/"
3. Read files: curl -sL "https://raw.githubusercontent.com/{owner}/{repo}/main/{path}"
```

## Why This Works

- `api.github.com` returns HTTP 200 (unlike `github.com:443` for git protocol)
- `raw.githubusercontent.com` serves individual files fast
- API calls are small (~70KB JSON) vs git clones (can be 200MB+)

## Pitfalls

- `ghfast.top` mirror unreliable for >1MB downloads (connection reset at 60-80%)
- `curl` exit code 56 = "schannel: server closed abruptly" on large files from mirrors
- Python execution from sandbox can't access `/tmp/` — use terminal grep/sed for quick parsing

## Pattern Used Successfully

This session studied these repos entirely via API + raw:
- anthropics/claude-code (READM, plugins, hooks.json, code-review workflow)
- garrytan/gstack (ARCHITECTURE.md, CLAUDE.md, SKILL.md.tmpl)
- affaan-m/ECC (the-longform-guide.md, README.zh-CN.md, HERMES-SETUP.md)
- modelcontextprotocol/servers, mcp-gateway, awesome-mcp-servers
