# Hermes 环境 Obsidian 配置

## Vault 结构

三个 vault 都位于 `D:\Hermes\` 下，存在嵌套关系：

| Vault | 路径 | 大小 | 默认 |
|-------|------|------|------|
| knowledge-base | `D:\Hermes\knowledge-base\` | 小（~100 个 md） | ✓ |
| Hermes | `D:\Hermes\` | 大（2000+ 文件） | |
| hermes-agent | `D:\Hermes\hermes-agent\` | 大（含 venv/node_modules） | |

## Hermes vault 排除规则

```json
{
  "userIgnoreFilters": [
    ".git/",
    ".venv/",
    "node_modules/",
    "__pycache__/",
    "*.pyc",
    "*.exe",
    "*.dll",
    "*.so",
    "*.asar",
    "*.bin",
    "*.pak",
    "*.dat",
    "audio_cache/",
    "image_cache/",
    "cache/",
    "bin/",
    "companion_bot/",
    "companion_bot_v3/",
    "cron/",
    "data/",
    "gateway-service/",
    "hooks/",
    "images/",
    "kanban/",
    "logs/",
    "lsp/",
    "memory/",
    "pairing/",
    "pastes/",
    "pending_messages/",
    "platforms/",
    "runtime/",
    "safety_shield/",
    "sandboxes/",
    "scaffolds/",
    "scripts/",
    "sessions/",
    "state/",
    "state-snapshots/",
    "tmp/",
    ".context/",
    ".github/",
    "knowledge-base/",
    "hermes-agent/"
  ],
  "showUnsupportedFiles": false
}
```

保留的目录：`skills/`、`Workspace/`、`eval/`、`industrial-protocols-bridge/`、`kicad-mcp-bridge/`、`kicad_projects/`、`memories/`

## hermes-agent vault 排除规则

```json
{
  "userIgnoreFilters": [
    ".git/",
    ".venv/",
    "venv/",
    "node_modules/",
    "__pycache__/",
    "*.pyc",
    "*.exe",
    "*.dll",
    "*.so",
    "*.asar",
    "hermes_agent.egg-info/",
    "docker/",
    "nix/",
    "native/",
    "tests/",
    "tests-js/",
    "apps/",
    "scripts/",
    "tools/",
    "audio_cache/",
    "logs/",
    "cron/",
    "data/",
    "mcp-research-data/",
    "optional-mcps/",
    "optional-skills/",
    "providers/",
    "web/",
    "website/",
    "ui-tui/",
    "tui_gateway/",
    "acp_adapter/",
    "contributors/",
    "datagen-config-examples/",
    "locales/",
    "assets/"
  ],
  "showUnsupportedFiles": false
}
```

保留的目录：`skills/`、`docs/`、`agent/`、`gateway/`、`hermes_cli/`、`plugins/`

## 修复记录

- 2026-08-05: hermes-agent 的 core-plugins.json 被 Obsidian 两次清空为 0 字节（可能因为加载中断），已重新写入；禁用 autoUpdates；配置两个 vault 的 userIgnoreFilters
