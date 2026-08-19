# External Project Synthesis — 2026-07-16

Scanning GitHub for Hermes-enhancing projects (created > 2026-06-16).

## Key Findings

### deja-vu (vshulcz/deja-vu, ⭐281)
**What it does**: Zero-dep binary that indexes existing agent session logs (Claude Code, Codex, etc.)
into a searchable memory layer with MCP recall.

**Design ideas worth borrowing**:
1. **Zero-dep single binary** — no Python venv, no npm install. Just drop a binary and it works.
   Hermes equivalent: we already have session_search (FTS5-backed SQLite), similar principle.
2. **Indexes existing logs, doesn't require new storage** — reads what agents already write.
   Hermes equivalent: session_search already does this. No gap here.
3. **Auto-recall on session start** — `install --auto` adds hook that injects relevant history
   before the user asks. THIS IS THE GAP — our knowledge base and session_search require
   explicit queries; there's no automatic context injection at session start.
4. **Secret redaction at index time** — strips API keys/JWTs before storing in cache.
   Hermes equivalent: security.redact_secrets in config.yaml already handles this.

**Actionable gap**: Auto-inject relevant session history at session start (A1 + D4 already
cover "search when asked", but proactive injection on cold start is missing).

### agent-memory-engine (uudam42/agent-memory-engine, ⭐122)
**What it does**: Local-first MCP server for persistent project memory with evidence-backed
memory tree (constraints, architecture, decisions, incidents, procedures).

**Design ideas worth borrowing**:
1. **MemoryNode hierarchy** — structured types: constraint/architecture/module/decision/incident/procedure.
   Each node links to source evidence (test output, code references, review notes).
   Hermes equivalent: knowledge-base with wikilinks. No gap on linking, but our nodes
   don't have a type taxonomy.
2. **Candidate staging → promotion** — reflection generates MemoryCandidates before
   promoting to live tree. Avoids polluting memory with unverified claims.
   Hermes equivalent: our `memory` tool saves immediately; no staging/review step.
3. **Confidence-aware promotion** — create/update/merge/suppress based on evidence quality.
   Hermes equivalent: not implemented.

**Actionable gap**: Memory type taxonomy + evidence linking. Our knowledge base nodes
could benefit from typed categories (constraint/decision/incident/procedure) and explicit
evidence links back to source code or test output.

## Decision

Both tools overlap significantly with our existing knowledge-base + session_search + memory system.
The unique gaps are:
1. Auto context injection on session start (from deja-vu)
2. Memory type taxonomy with evidence linking (from agent-memory-engine)

Neither warrants installing a new tool — these are feature ideas to fold into the
existing knowledge-base system incrementally.
