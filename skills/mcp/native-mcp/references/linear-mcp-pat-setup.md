# Linear MCP: PAT (Personal Access Token) Setup

## Problem

Linear MCP uses OAuth 2.1 PKCE by default. Tokens expire, causing `hermes mcp list` to show "fail" status. Re-authenticating via `hermes mcp login linear` works temporarily but is tedious (every terminal session).

## Solution: Switch to PAT

Linear supports Personal Access Tokens for API authentication. PATs don't expire until manually revoked.

## Steps

### 1. Create PAT
Go to https://linear.app/settings/api → "Personal API keys" → "Create new API key" → name it (e.g. `hermes`) → copy the token (format: `lin_api_...`).

### 2. Remove old OAuth config
```bash
hermes mcp remove linear
```

### 3. Store token in .env
```bash
echo 'MCP_LINEAR_API_KEY=lin_api_...' >> ~/.hermes/.env
```

### 4. Re-add with header auth
```bash
hermes config set mcp_servers.linear.url https://mcp.linear.app/mcp
hermes config set mcp_servers.linear.auth header
hermes config set mcp_servers.linear.enabled true
```

### 5. Set Authorization header (CRITICAL: use actual token, not ${VAR})

Using `hermes config set` from terminal may truncate/redact the value. Use `execute_code`:

```python
import subprocess
subprocess.run([
    'hermes', 'config', 'set',
    'mcp_servers.linear.headers.Authorization',
    'Bearer lin_api_YOUR_ACTUAL_TOKEN'
])
```

### 6. Reload
```
/reload-mcp
```

## Why `${MCP_LINEAR_API_KEY}` doesn't work in CLI

Hermes has two code paths for MCP config resolution:

| Path | Function | Interpolates `${VAR}`? |
|------|----------|----------------------|
| Agent runtime | `_load_mcp_config()` in `tools/mcp_tool.py` | ✅ Yes |
| CLI commands | `_get_mcp_servers()` in `hermes_cli/mcp_config.py` | ❌ No |

`hermes mcp test`, `hermes mcp add`, and the CLI probe all use the second path. Headers like `Bearer ${MCP_LINEAR_API_KEY}` are sent literally, causing 401.

## Technical Details

- Linear MCP endpoint: `https://mcp.linear.app/mcp`
- Auth header: `Authorization: Bearer <PAT>` (NOT `x-api-key`)
- Required Accept header: `application/json, text/event-stream` (Hermes SDK may auto-add)
- PAT format: `lin_api_` followed by 42 chars (48 total)
- 35 tools discovered on successful connection

## Verification

```bash
hermes mcp test linear
# Should show: ✓ Connected (8087ms), ✓ Tools discovered: 35
```

## Startup Timeout — Intermittent "fail" Status

Linear MCP HTTP handshake takes ~15s. Default `connect_timeout` (60s) is usually enough but network hiccups during startup probe can cause false "failed" status. The background reconnection recovers, but the startup probe shows red.

**Fix**: Increase `connect_timeout` to 90s:
```bash
hermes config set mcp_servers.linear.connect_timeout 90
```

This reduces false failures without any downside — the timeout only applies during the initial connection handshake.

## Rolling Back to OAuth

If needed:
```bash
hermes mcp remove linear
hermes mcp install linear  # From catalog, uses OAuth by default
```
