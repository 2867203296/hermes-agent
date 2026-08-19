# OpenClaw + 百炼 Coding Plan 部署

## 概述

OpenClaw 是多通道 AI Agent 网关（npm 包），支持 Anthropic 兼容 API。配合百炼 Coding Plan 可实现免费使用 qwen3.7-plus、kimi-k2.5、glm-5、MiniMax-M2.5 等模型。

- npm 包：`openclaw` (v2026.6.11)
- 安装目录：`D:\openclaw\`
- 配置文件：`D:\openclaw\openclaw.json`

## 百炼 Coding Plan

- 端点：`https://coding.dashscope.aliyuncs.com/apps/anthropic`
- API 格式：`anthropic-messages`（Anthropic 兼容）
- 认证：百炼 API Key（与 CLI 相同）
- 免费额度：Coding Plan 独立免费配额
- 支持模型（支持文本+图片输入的标 ⭐）：
  - qwen3.7-plus ⭐（100 万上下文）
  - qwen3.6-plus ⭐
  - qwen3.5-plus ⭐
  - qwen3-max-2026-01-23
  - qwen3-coder-next
  - qwen3-coder-plus
  - MiniMax-M2.5
  - glm-5
  - glm-4.7
  - kimi-k2.5 ⭐

## 安装步骤

```bash
# 1. 创建目录
mkdir -p /d/openclaw

# 2. 安装（国内用 npmmirror）
cd /d/openclaw && npm install openclaw --registry https://registry.npmmirror.com

# 3. 写配置文件（openclaw.json）
```

## 配置模板

```json
{
  "models": {
    "mode": "merge",
    "providers": {
      "bailian-coding-plan": {
        "baseUrl": "https://coding.dashscope.aliyuncs.com/apps/anthropic",
        "apiKey": "<API_KEY>",
        "api": "anthropic-messages",
        "models": [ ... ]
      }
    }
  },
  "agents": {
    "defaults": {
      "model": { "primary": "bailian-coding-plan/qwen3.7-plus" }
    }
  },
  "gateway": { "mode": "local", "auth": { "mode": "none" } }
}
```

完整配置见 `D:\openclaw\openclaw.json`。

## 启动

```bash
# 设置 PATH（如需要）
export PATH="/d/openclaw/node_modules/.bin:$PATH"

openclaw gateway restart
```

## 本机安装状态

- 安装日期：2026-07-04
- 状态：**已安装** — 通过 `npm install -g openclaw --registry https://registry.npmmirror.com` 全局安装成功（306 包）
- 配置文件：已写入 `D:\\openclaw\\openclaw.json` 和 `~/.openclaw/openclaw.json`
- API Key：已配置（末尾 133b）
- 注意：`--prefix /d/openclaw` 配合 `-g` 会冲突导致文件安装失败，直接用 `-g` 全局安装

## Coding Plan 连通性问题

2026-07-04 测试：用普通百炼 API Key 访问 `https://coding.dashscope.aliyuncs.com/apps/anthropic/messages` 返回 "Connection Refused"。可能原因：
1. Coding Plan 需要单独开通（非自动随 API Key 激活）
2. 可能需要专门的 Coding Plan API Key
3. 端点可能已变更

普通百炼 DashScope API（`https://dashscope.aliyuncs.com/compatible-mode/v1`）完全正常。

## Windows 故障排除

### 问题 1：PowerShell 直接敲 `openclaw` 报"无法识别此脚本"

**根因**：`D:\openclaw\` 目录下同时存在三个入口文件：`openclaw`（bash 脚本）、`openclaw.cmd`、`openclaw.ps1`。PowerShell 优先匹配无扩展名的 bash 脚本，Windows 不认识。

**解决**：删掉 bash 脚本，让 PowerShell 通过 PATHEXT 自动匹配 `.cmd`：

```bash
rm /d/openclaw/openclaw
```

### 问题 2：`openclaw` 未在 PATH 中，每次要 cd 到目录

**解决**：将 `D:\openclaw` 加入用户 PATH 最前面：

```python
# 用 PowerShell 设置（避免 setx 的 1024 字符截断问题）
import subprocess
subprocess.run(['powershell.exe', '-NoProfile', '-Command',
    '[Environment]::SetEnvironmentVariable("Path", "D:\\openclaw;" + '
    '[Environment]::GetEnvironmentVariable("Path", "User").Replace("D:\\openclaw;", ""), "User")'],
    capture_output=True, timeout=10)
```

设置后需**重启终端**生效。

### 问题 3：npm 全局旧版卸载不干净，残留文件导致运行时崩溃

**症状**：`openclaw` 启动后报 `Cannot find module 'C:\Users\<user>\AppData\Roaming\npm\node_modules\openclaw\dist\...'`

**根因**：`npm uninstall -g openclaw` 会报 `EPERM` 无法删除某些锁定 .node 文件（如 `win32-console-mode.node`），删除部分文件后残留损坏的目录结构。OpenClaw 的模块解析仍然找到旧路径并尝试加载。

**解决**：卸载后手动清残留：

```bash
# 1. 卸载全局包
npm uninstall -g openclaw

# 2. 清 npm bin 目录下的快捷方式
rm -f "$HOME/AppData/Roaming/npm/openclaw" \
      "$HOME/AppData/Roaming/npm/openclaw.cmd" \
      "$HOME/AppData/Roaming/npm/openclaw.ps1"

# 3. 清残留的 node_modules 临时目录
rm -rf "$HOME/AppData/Roaming/npm/node_modules/.openclaw-"*
```

**验证**：确保 `$HOME/AppData/Roaming/npm/node_modules/openclaw` 目录不存在，且 `openclaw` 命令指向 `D:\openclaw\openclaw.cmd`。
