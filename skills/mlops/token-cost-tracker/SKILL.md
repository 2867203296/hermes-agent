---
name: token-cost-tracker
description: Hermes Token 用量和费用追踪器。受 Splitrail 启发，本地 SQLite 存储，支持 log/report/mcp 三种模式。
triggers:
  - 查 token 用量
  - 查 API 费用
  - 统计模型花费
  - token cost tracking
---

# Token Cost Tracker

## 概述

受 Piebald-AI/Splitrail (210⭐) 设计启发，用 Python 实现的本地 Token 用量和费用追踪器。零依赖，SQLite 存储。

## 用法

```bash
PY="D:/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe"
TRACKER="D:/Hermes/scripts/token_tracker.py"

# 查看定价
$PY $TRACKER pricing

# 记录一次调用
$PY $TRACKER log <provider> <model> <tokens_in> <tokens_out> [session_id] [notes]

# 查看近7天报告
$PY $TRACKER report 7

# MCP JSON 输出
$PY $TRACKER mcp daily    # 今日统计
$PY $TRACKER mcp summary  # 30天摘要
```

## 支持的 Provider 定价

| Provider | Input $/1M | Output $/1M |
|----------|-----------|-------------|
| deepseek | 0.27 | 1.10 |
| deepseek-r1 | 0.55 | 2.19 |
| bailian | 0.50 | 2.00 |
| anthropic | 3.00 | 15.00 |
| openai | 2.50 | 10.00 |
| bailian-anthropic | 1.00 | 5.00 |

## 数据存储

SQLite 数据库位置：`~/.hermes/token_usage.db`

可设环境变量 `HERMES_TOKEN_DB` 自定义路径。

## 集成方式

### 手动记录
每次对话结束后手动记录估算的 token 数。

### Cron 自动统计
可配置 cron job 定期生成报告：
```
cron: 0 9 * * *
prompt: 运行 token_tracker.py report 1 查看昨日用量
```

### MCP 集成
将 tracker 注册为 MCP tool，Agent 可查询自己的用量。
