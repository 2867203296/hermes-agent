---
name: obsidian-vault-repair
description: Obsidian vault 打不开/卡死的三根因排查修复。Windows + 国内网络 + 大vault。
triggers:
  - Obsidian 打不开
  - obsidian 卡在加载仓库中
  - vault 加载失败
  - obsidian 启动卡死
---

# Obsidian Vault 修复

## 概述

Obsidian 无法启动或卡在"加载仓库中"通常有 3 个根因，按优先级排查。

## 排查三根因

### 1. core-plugins.json 损坏

**症状：** 启动后卡在"加载仓库中"，进度条不动。

**检查：** vault 的 `.obsidian/core-plugins.json` 是否为 0 字节。

**修复：**
```
从正常 vault 复制 core-plugins.json 覆盖，或写入最小有效内容（默认 696 字节）。
正常配置示例（复制到损坏文件）：
```

```json
{
  "file-explorer": true,
  "global-search": true,
  "switcher": true,
  "graph": true,
  "backlink": true,
  "canvas": true,
  "outgoing-link": true,
  "tag-pane": true,
  "properties": false,
  "page-preview": true,
  "daily-notes": true,
  "templates": true,
  "note-composer": true,
  "command-palette": true,
  "slash-command": false,
  "editor-status": true,
  "bookmarks": true,
  "markdown-importer": false,
  "zk-prefixer": false,
  "random-note": false,
  "outline": true,
  "word-count": true,
  "slides": false,
  "audio-recorder": false,
  "workspaces": false,
  "file-recovery": true,
  "publish": false,
  "sync": false
}
```

### 2. 自动更新下载卡死（国内网络）

**症状：** Obsidian 日志反复显示 `Downloading update from https://github.com/...`。

**根因：** GitHub Releases 下载更新包（.asar.gz）极慢，阻塞启动。

**修复：**
- 编辑 `%APPDATA%/obsidian/obsidian.json`，设置 `config.autoUpdates = false`
- 删除更新缓存：`%LOCALAPPDATA%/obsidian/pending-update` 和 `%LOCALAPPDATA%/Obsidian/pending-update`

### 3. Vault 文件过多导致索引卡死

**症状：** vault 根目录下有 1000+ 文件（项目代码、venv、node_modules 等），首次索引时卡死。

**修复：** 配置 `.obsidian/app.json` 的 `userIgnoreFilters`：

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
    "*.bin",
    "*.pak",
    "*.dat",
    "audio_cache/",
    "image_cache/",
    "cache/",
    "logs/",
    "tmp/",
    "temp/"
  ]
}
```

**注意：**
- 排除嵌套子 vault（如 `knowledge-base/`、`hermes-agent/`），避免嵌套索引冲突
- 首次加载即使有排除规则，较大的 vault 仍需 30-120 秒完成首次索引，之后秒开
- 清理 `%APPDATA%/obsidian/Cache`、`Code Cache`、`GPUCache` 等目录可加速

## 修复后验证

1. 启动 Obsidian
2. 默认使用最小 vault（如 knowledge-base）秒开
3. 通过左下角 vault 名称切换到大 vault，等待首次索引完成
4. 索引完成后所有 vault 应能正常切换

## 关键路径

| 路径 | 说明 |
|------|------|
| `%APPDATA%/obsidian/obsidian.json` | vault 列表 + autoUpdates 配置 |
| `%APPDATA%/obsidian/obsidian.log` | 启动日志（排查更新下载卡死） |
| `%LOCALAPPDATA%/obsidian/` | 更新缓存、运行时缓存 |
| `<vault>/.obsidian/core-plugins.json` | 核心插件开关 |
| `<vault>/.obsidian/app.json` | vault 级配置 + userIgnoreFilters |

## 注意事项

- Obsidian 1.12.7 键鼠操作用 `delivery_mode='foreground'`（Chrome_WidgetWin_1 拒绝后台 key combo）
- 不要用 `python-docx` / `yaml.dump()` 编辑 Obsidian 的 JSON 配置（用 json 库，不用 yaml）
- 嵌套 vault（子目录也是独立 vault）必须互斥排除，否则双重索引
