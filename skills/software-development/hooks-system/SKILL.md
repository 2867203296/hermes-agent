---
name: hooks-system
description: "PreToolUse / PostToolUse / Stop / UserPromptSubmit hook framework for Hermes. Inspired by Claude Code's hookify plugin."
version: 2.0.0
triggers:
  - hook
  - hooks
  - "run hook"
  - "setup hooks"
  - "configure hooks"
  - "new hook type"
  - DirectoryAdded
  - SubagentSpawn
  - SandboxCheck
  - "hook failure"
allowed-tools:
  - Bash
  - Read
  - Write
  - Glob
  - Grep
---

# Hooks System

A lightweight hook framework for Hermes that runs Python scripts at four lifecycle events:

| Event | When | Use Case |
|-------|------|----------|
| `PreToolUse` | Before any tool call | Lint check, format verify, security scan |
| `PostToolUse` | After any tool call | Auto-commit, notify, cache update, **dashboard tracking** |
| `Stop` | Session end | Save context, cleanup, persist learnings |
| `UserPromptSubmit` | Before user message processed | Inject rules, filter sensitive input |

## Configuration

Hooks are configured via `hooks.json`. The canonical template (with safety-shield + dashboard tracking)
is at `templates/hooks.json`. On Windows, use absolute Python paths — the template already uses
`D:/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe`.

## Hook Script Interface

Each hook script receives context via environment variables:

| Variable | Contains |
|----------|----------|
| `HERMES_HOOK_EVENT` | Event type (PreToolUse/PostToolUse/Stop/UserPromptSubmit) |
| `HERMES_TOOL_NAME` | Tool being called (Pre/PostToolUse only) |
| `HERMES_TOOL_ARGS` | JSON string of tool arguments |
| `HERMES_SESSION_ID` | Current session ID |
| `HERMES_CWD` | Working directory |

Script exit codes:
- `0`: Pass (allow the action)
- `1`: Soft block (warn but proceed)
- `2`: Hard block (reject the action)

## Usage

Load this skill, then:

1. **Setup:** Copy `hooks.json` to `~/.hermes/hooks/hooks.json`
2. **Customize:** Edit hooks for your project
3. **Test:** Run individual hook scripts to verify
4. **Enable:** Hooks run automatically when this skill is loaded

## Example Hooks

See `examples/` directory:
- `lint_check.py` — Run linter before file writes
- `auto_format.py` — Auto-format after file edits
- `save_learnings.py` — Persist key findings on session stop
- `post_track.py` 🆕 — Auto-track skill/tool usage to knowledge graph dashboard (`D:\Hermes\hooks\post_track.py`). Maps tools to skills, calls track.py to update session-state.json after each tool call. Dashboard polls every 4-5 seconds.

## Real-World PreToolUse Hook: Safety Shield

The `safety-shield` skill (`D:\\Hermes\\safety_shield\\shield.py`) demonstrates a full PreToolUse
pattern with exit-code-based blocking:

- **PreToolUse `check`** — loads `blocklist.json`, matches tool+args against known-failure patterns,
  exits 2 (hard block) with reason + alternative on match
- **PostToolUse `learn`** — detects failure signals in tool results, logs to `failures.jsonl`,
  auto-adds to blocklist after 3 consecutive failures
- Hook config in `D:\\Hermes\\hooks\\hooks.json` uses `"tools"` filtering to scope hooks
  to specific tool names (e.g., `terminal`, `mcp_gateway_gateway_invoke`)

This is the recommended template for any PreToolUse hook that needs to intercept
and block tool calls before execution. Key design:
- Use exit code 2 for hard blocks (the agent must pick a different approach)
- Provide a clear `alternative` in the block message so the agent knows what to do next
- Scope hooks via `tools` array to avoid running on every tool call

## Pitfalls

- **Windows Python path**: `python3` may not exist from git-bash. Use `uv python find` to get the real path, then use the full absolute path in hooks.json commands. Example: `/d/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe` instead of `python3`.
- **Hermes 无原生 PostToolUse 运行时触发**：hooks-system 是行为模式（Agent 自觉检查 hook 配置并执行脚本），非 Hermes 核心运行时自动调用。config.yaml 中 `hooks.PostToolUse` 配置不保证自动触发。实际替代方案：每轮回复结束时批量运行追踪脚本。

## 技能图谱仪表盘追踪 Hook

已实现 `D:\Hermes\hooks\post_track.py` — PostToolUse hook 脚本，读取 `HERMES_TOOL_NAME`/`HERMES_TOOL_ARGS` 环境变量，自动调用 `track.py` 更新 `session-state.json`。

覆盖面：skill_view、skill_manage、write_file、patch、terminal、search_files、web_search、execute_code、memory 等所有常用工具。

配置：`D:\Hermes\hooks\hooks.json` 已含完整 PostToolUse hook 定义。

局限性：依赖 Agent 主动检查 hook 配置（非自动），实际采用轮次批量追踪补充。参见 `scripts/post_track.py`。

### track.py 增强 — Agentic Tracing (2026-07-14)

`D:\Hermes\knowledge-base\技能图谱\track.py` 已增强，受 RagaAI-Catalyst 设计启发：

- **耗时追踪**：`track.py tool <name> <target> [duration_ms] [success]` — 记录每次工具调用的耗时
- **成功率统计**：自动累计 total/successful/failed 计数
- **统一报告**：`track.py report` — 生成 Agentic Tracing 报告（工具统计 + Token 费用），整合 `token_tracker.py` 输出
- **向后兼容**：load_state() 自动合并旧格式数据，不会因缺少新字段而崩溃

### 配套工具链

完整的 Agent 可观测性工具链：

| 工具 | 路径 | 用途 |
|------|------|------|
| track.py | `D:/Hermes/knowledge-base/技能图谱/track.py` | 会话级工具追踪 + 报告 |
| token_tracker.py | `D:/Hermes/scripts/token_tracker.py` | 跨会话 Token 用量 + 费用 |
| mcp_audit.py | `D:/Hermes/scripts/mcp_audit.py` | MCP 安全审计（受 MCPTrustChecker 启发）|
| skill_registry.py | `D:/Hermes/scripts/skill_registry.py` | 技能注册中心（受 Observal 启发）|

这些工具通过 PostToolUse hook 自动串联：每次工具调用 → post_track.py → track.py 记录 → session-state.json → 仪表盘展示。

## Integration with Hermes

This skill works as a **session wrapper**. When loaded:
1. Intercepts tool calls by watching for tool invocation patterns
2. Runs configured pre/post hook scripts
3. Records hook results to `~/.hermes/hooks/log.jsonl`

## Architecture Note

This is a **user-space hook system** — it leverages Hermes' own awareness of tool calls rather than modifying core code. The agent checks hook configuration before and after each tool use, running scripts as shell commands.

## 新增 Hook 类型（v2.0）— 借鉴 Claude Code v2.1.219

Claude Code v2.1.219 引入了多个新 hook 事件，拓展了 hook 系统的能力边界。

### DirectoryAdded

当 Agent 注册新的工作目录时触发（`/add-dir` 或 SDK `register_repo_root`）：
- 场景：子 Agent 被分配到新的代码库目录
- 动作：自动注入项目规则文件（AGENTS.md/.cursorrules）、检查 .gitignore

### SubagentSpawn（v2.0 新增）

当子 Agent 被创建时触发：
- 环境变量：`HERMES_SUBAGENT_DEPTH`（嵌套深度 0-3）、`HERMES_SUBAGENT_ROLE`
- 场景：在子 Agent 启动前注入安全策略、网络白名单
- 动作：按深度自动降级工具权限（参考 safety-shield v2.0）

### SandboxCheck（v2.0 新增）

当子 Agent 执行网络/文件操作前触发：
- 场景：子 Agent 试图访问外部网络或写入敏感目录
- 动作：检查网络白名单、文件路径黑名单
- 退出码 2 = 硬拦截，附带替代方案

### 故障分类（v2.0 新增）— 借鉴 Claude Code structured failure categories

Claude Code v2.1.219 新增 self-hosted runner 的结构化故障分类：

| 类别 | 含义 | 恢复策略 |
|------|------|----------|
| `hook_error` | Hook 脚本自身崩溃 | 禁用该 hook，继续执行 |
| `runner_crash` | 执行器进程崩溃 | 重启 runner，恢复会话 |
| `config_error` | 配置格式/路径错误 | 输出诊断，人工修复 |
| `timeout` | 操作超时 | 重试 1 次，仍失败则降级 |
| `permission_denied` | 权限不足 | 提示用户授权 |

Hook 脚本退出码映射：
- `0`: PASS
- `1`: SOFT_BLOCK（警告但放行）
- `2`: HARD_BLOCK（拒绝，附替代方案）
- `3`: HOOK_ERROR（hook 自身故障，记录并跳过）
