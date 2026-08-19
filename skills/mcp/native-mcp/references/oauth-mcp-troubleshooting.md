# OAuth MCP Server Troubleshooting

Some MCP servers (e.g. Linear, n8n, GitHub) use OAuth 2.1 PKCE for authentication.
The OAuth token has a finite lifetime — when it expires, the MCP server shows
**"fail"** in `hermes mcp list` and tools become unavailable.

## Diagnosis

```bash
hermes mcp list          # shows "fail" status
hermes mcp test <name>   # confirm — will fail with auth error
```

## Fix 1: Re-authenticate (quick, temporary)

Force a fresh OAuth flow to get a new token:

```bash
hermes mcp login <name>
```

This opens a browser for OAuth. Works for the current token cycle.
Best used when the failure is intermittent and you don't want to change config.

## Fix 2: Switch to PAT / API key (permanent)

Many services support header-based auth as an alternative to OAuth.
This eliminates token expiry entirely.

### Linear example

1. Create a PAT at https://linear.app/settings/api
2. Remove the OAuth config and re-add with header auth:

```bash
hermes mcp remove linear
hermes mcp add linear --url https://mcp.linear.app/mcp --auth header
```

The `--auth header` flag configures the server to use an `Authorization` header
with the PAT. Hermes prompts for the header value during setup.

### Generic pattern

For any OAuth MCP server that supports API keys:

```bash
hermes mcp remove <name>
hermes mcp add <name> --url <url> --auth header
```

## When OAuth is the only option

Some servers (e.g. those behind corporate SSO) only support OAuth.
In that case, set up a cron job to periodically refresh:

```bash
hermes cron create "0 */6 * * *" --prompt "Run: hermes mcp login <name>"
```

Or handle it manually when tools stop working — the agent will typically report
the failure in its response when it tries to call an MCP tool and gets an error.
