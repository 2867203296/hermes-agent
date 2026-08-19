# 阿里云百炼 CLI 安装与配置

## 概述

阿里云百炼 CLI（`bailian-cli`）提供全模态 AI 能力，包括视觉、图像生成、视频生成、语音合成、语音识别、联网搜索等 10+ 项服务。通过 npm 全局安装，命令为 `bl` / `bailian`。

官网：https://bailian.aliyun.com/cli/install.md

## 可用能力

| 命令 | 功能 |
|------|------|
| `bl text chat` | 文本对话（OpenAI 兼容 / DashScope） |
| `bl omni` | 多模态对话（Qwen-Omni，文本+音频输出） |
| `bl image generate` | 图像生成（Qwen-Image / wan2.x） |
| `bl image edit` | 图像编辑 |
| `bl video generate` | 视频生成（文本/图片→视频） |
| `bl video edit` | 视频编辑 |
| `bl video ref` | 多主体参考视频生成 |
| `bl vision describe` | 图像/视频描述（Qwen-VL） |
| `bl app call` | 调用百炼应用（Agent/工作流） |
| `bl app list` | 列出可用应用 |
| `bl memory add` | 长期记忆 |

## 安装步骤

### 前提条件
- Node.js >= 22.12.0
- npm（唯一允许的包管理器）

### 安装

```bash
# 1. 检查 Node 版本
node -v  # 需 >= 22.12.0

# 2. 安装 CLI（仅用 npm）
npm install -g bailian-cli

# 3. 验证
bl --version     # 输出如 bl 1.6.1
where bl         # Windows 确认在 PATH

# 4. 安装 Skills
npx skills add modelstudioai/cli --all -g
```

### 认证

```bash
# ⚠️ 阿里云国内直连，不要走代理！
unset https_proxy http_proxy HTTPS_PROXY HTTP_PROXY

# 推荐：浏览器登录
bl auth login --console

# 备选：API Key 登录
bl auth login --api-key sk-xxxx

# 验证
bl auth status --output json
```

**获取 API Key**：https://bailian.console.aliyun.com/cn-beijing/?tab=app#/api-key

### 费用

阿里云百炼采用按量付费 + 免费额度模式：
- 新用户每月有免费 token 额度
- 各模型价格不同，详见控制台
- 不是会员制，按实际使用量计费

## 避坑

1. **代理问题**：百炼 API 走阿里云国内域名，**不能走代理**。走代理会报 "fetch failed"。安装时如果用代理下载 npm 包没问题，但 `bl auth login` 和 `bl` 调用必须直连。

2. **Node 版本**：严格要求 >= 22.12.0。低于此版本 CLI 可能无法运行。

3. **包管理器**：必须用 `npm`，不能用 `pnpm` 或 `yarn`。

4. **API Key 安全**：不要在聊天记录中明文贴完整 Key。使用 `bl auth login` 持久化存储。

## 作为 Hermes 视觉模型使用

百炼的视觉模型可以配置为 Hermes 的 `auxiliary.vision` 模型：

```yaml
# config.yaml
providers:
  bailian:
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
    api_key: sk-xxxx

auxiliary:
  vision:
    provider: bailian
    model: qwen3-vl-plus   # 推荐：思考/非思考双模式，视觉 coding + 空间感知 + 长视频理解
```

旧版 `qwen-vl-max` 也可用但 `qwen3-vl-plus` 更强。

详见 `references/computer-use-vision-fix.md`。

## 百炼 Coding Plan（OpenClaw / Anthropic 兼容接口）

百炼 Coding Plan 提供 Anthropic 兼容 API 端点，可直接接入 Claude Code、OpenClaw、Cline 等框架：

- **端点**：`https://coding.dashscope.aliyuncs.com/apps/anthropic`
- **认证**：API Key（与百炼 CLI 相同）
- **免费额度**：Coding Plan 有独立免费配额
- **支持模型**：qwen3.7-plus（图片+文本）、qwen3-coder-plus、kimi-k2.5、glm-5、MiniMax-M2.5 等
- **上下文**：qwen3.7-plus 支持 100 万 token 上下文

### OpenClaw 配置示例

```json
{
  "models": {
    "providers": {
      "bailian-coding-plan": {
        "baseUrl": "https://coding.dashscope.aliyuncs.com/apps/anthropic",
        "apiKey": "sk-xxxx",
        "api": "anthropic-messages",
        "models": [
          {"id": "qwen3.7-plus", "input": ["text", "image"], "contextWindow": 1000000}
        ]
      }
    }
  }
}
```

配置文件位置：`D:\openclaw\openclaw.json`（如果已部署 OpenClaw）。

## 本机安装记录

- 安装日期：2026-07-04
- CLI 版本：bl 1.6.1
- Node 版本：v22.20.0
- npm 版本：11.16.0
- API Key：已配置（末尾 133b）
- Skills：已安装（bailian-cli），安装到 72 个 agent
