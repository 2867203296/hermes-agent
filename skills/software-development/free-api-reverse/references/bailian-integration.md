# 阿里云百炼 — 免费额度 AI API 接入

## 概述

阿里云百炼提供免费额度，支持 OpenAI 兼容和 Anthropic 兼容两套接口。
单个 API Key 可同时调用 10+ 种模型能力（文本/视觉/图像/视频/语音）。

## 两套接口

### OpenAI 兼容 (视觉/基础调用)
- Base URL: `https://dashscope.aliyuncs.com/compatible-mode/v1`
- 鉴权: `Authorization: Bearer sk-xxx`
- 视觉模型: `qwen3-vl-plus` (最新), `qwen-vl-max`
- 适用: Hermes auxiliary vision, 标准 chat

### Anthropic 兼容 (Coding Plan / 高级模型)
- Base URL: `https://dashscope.aliyuncs.com/apps/anthropic`
- 鉴权: `x-api-key: sk-xxx` + `anthropic-version: 2023-06-01`
- 模型: `qwen3.7-max`, `qwen3-coder-plus`, `kimi-k2.5`, `glm-5` 等
- 返回格式: Anthropic Messages (含 thinking block)
- 适用: 备选模型、长上下文任务

## Hermes 配置

```yaml
providers:
  bailian:                          # OpenAI兼容，视觉用
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
    api_key: sk-xxx
  bailian-anthropic:                # Anthropic兼容，备选模型
    base_url: https://dashscope.aliyuncs.com/apps/anthropic
    api_key: sk-xxx
    api_mode: anthropic_messages

auxiliary:
  vision:
    provider: bailian
    model: qwen3-vl-plus
```

## CLI 工具

```bash
# 安装
npm install -g bailian-cli
npx skills add modelstudioai/cli --all -g

# 认证
bl auth login --api-key sk-xxx

# 使用
bl vision describe --image photo.jpg
bl image generate --prompt "一只猫"
bl text chat --message "你好"
```

## 免费额度

新用户每月有免费 token 额度。按量计费模式下，qwen3-vl-plus 等模型日常使用完全免费。

## 与逆向 API 的区别

| | 逆向 API (即梦等) | 百炼官方 API |
|---|---|---|
| 稳定性 | 随时可能失效 | 官方保证 |
| 额度 | 平台各自限制 | 统一免费额度 |
| 模型 | 单一平台 | 10+ 模型 |
| 维护 | 需跟踪签名更新 | 无需维护 |
