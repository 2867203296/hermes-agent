# 百炼第三方工具集成

将百炼 API 接入 OpenClaw、ChatBox、Cursor 等第三方 AI 工具。

## 端点对比

| 方案 | Base URL | API 模式 | 需要订阅 |
|------|----------|----------|----------|
| 按量计费 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | OpenAI Completions | 否 |
| 按量计费(Anthropic) | `https://dashscope.aliyuncs.com/apps/anthropic` | Anthropic Messages | 否 |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/apps/anthropic` | Anthropic Messages | 是(月付) |
| Token Plan 团队版 | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` | Anthropic Messages | 是(按坐席) |

## OpenClaw 配置示例

配置文件路径：项目根目录 `openclaw.json`

### 按量计费（OpenAI 兼容）

```json
{
  "models": {
    "mode": "merge",
    "providers": {
      "bailian-payg": {
        "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "apiKey": "sk-xxx",
        "api": "openai-completions",
        "models": [
          {
            "id": "qwen3.7-plus",
            "name": "qwen3.7-plus",
            "reasoning": false,
            "input": ["text", "image"],
            "contextWindow": 1000000,
            "maxTokens": 65536
          }
        ]
      }
    }
  },
  "agents": {
    "defaults": {
      "model": { "primary": "bailian-payg/qwen3.7-plus" }
    }
  }
}
```

### Coding Plan（Anthropic 兼容，需订阅）

```json
{
  "models": {
    "providers": {
      "bailian-coding-plan": {
        "baseUrl": "https://coding.dashscope.aliyuncs.com/apps/anthropic",
        "apiKey": "sk-xxx",
        "api": "anthropic-messages",
        "models": [...]
      }
    }
  }
}
```

## 关键区别

- **api 字段**：按量计费用 `openai-completions`，Coding Plan 用 `anthropic-messages`
- **baseUrl**：按量计费和 Coding Plan 是不同的域名，不能混用
- Coding Plan 端点不通时，检查是否已在百炼控制台开通订阅
- 免费额度模型列表以百炼控制台实际显示为准

## 启动

配置完成后终端直接运行 `openclaw` 即可。
