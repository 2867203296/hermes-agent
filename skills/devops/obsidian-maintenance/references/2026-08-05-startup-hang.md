# 2026-08-05 Obsidian 启动卡死案例

## 症状

用户反馈 Obsidian 打不开。实际表现：启动后窗口显示"加载仓库中..."，进度条走到 90% 后完全卡死不动。

## 排查过程

1. 确认 Obsidian 安装在 `D:\sofeware\obsidian\`，桌面快捷方式指向正确
2. 用 `computer_use` 截图看到进度条卡在 90%
3. 查看 `obsidian.log` 发现反复出现：
   ```
   Downloading update from https://github.com/obsidianmd/obsidian-releases/releases/download/v1.13.4/obsidian-1.13.4.asar.gz
   ```
4. 检查三个 vault 的 `.obsidian/core-plugins.json`：
   - `D:\Hermes\hermes-agent\.obsidian\core-plugins.json` → **0 字节**
   - `D:\Hermes\.obsidian\core-plugins.json` → 正常
   - `D:\Hermes\knowledge-base\.obsidian\core-plugins.json` → 正常

## 根因（两个叠加）

### 根因 1：core-plugins.json 空文件

`hermes-agent\.obsidian\core-plugins.json` 为 0 字节空文件。Obsidian 在加载 vault 时需要解析核心插件配置，读到空文件后进入异常状态。

### 根因 2：GitHub 自动更新阻塞

Obsidian 检测到 1.13.4 新版本后，自动从 GitHub Releases 下载 `obsidian-1.13.4.asar.gz`。国内网络下 GitHub Releases 大文件下载极慢（甚至超时），下载过程阻塞了 vault 加载流程。

## 修复步骤

1. 用 knowledge-base 的正常配置覆盖 hermes-agent 的空文件
2. 在 obsidian.json 中设置 `"config": {"autoUpdates": false}` 禁用自动更新
3. 清理 pending-update 缓存目录
4. hermes-agent vault 太大索引慢，切到 knowledge-base vault 作为默认启动 vault

## 关键教训

- Obsidian 的 `core-plugins.json` 必须是有效 JSON，空文件直接导致启动卡死
- 国内环境下 Obsidian 自动更新必关，否则每次启动都可能因下载卡住
- hermes-agent 目录作为 Obsidian vault 太重了（数百个 skill 文件），不适合作为日常 vault
