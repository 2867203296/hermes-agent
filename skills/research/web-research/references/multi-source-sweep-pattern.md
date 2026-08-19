# 多源并行扫描模式（2026-07-30 验证）

## 概述

大范围趋势扫描的标准流程：4-5 个 `execute_code` 并行调用，覆盖 HN + GitHub + arXiv + 网页提取。

## 调用编排

### 第1轮（并行）
1. **HN 头条筛选** — topstories 50条，按关键词过滤 AI/非AI
2. **GitHub 主维度** — 8-10 个核心查询（agent/mcp/coding/video/computer-use 等）
3. **深挖 URL** — 对关键文章做网页提取

### 第2轮（并行，GitHub 限速后）
4. **GitHub 补充维度** — 另 8-10 个查询（安全/隐私/终端/前端/嵌入式等）
5. **HN 历史搜索** — Algolia API 搜过去热门但跟当前趋势相关的帖子
6. **项目 README 深读** — 对高分 repo 拉取 README 理解设计

### 第3轮（收尾）
7. **综合文档写入** — 知识库 + 扫描参考 + 技能更新

## 关键词库（已验证有效）

### AI/Agent 关键词
```
agent, ai, llm, gpt, model, neural, deep, openai, claude, gemini,
training, inference, reasoning, mcp, computer use, browser, autonomous,
orchestrat, swarm, video gen, diffusion, coding, codex, copilot, token,
context, memory, rag, robot, edge, hardware, chip, trend, breakthrough
```

### 扩展关键词（非AI技术趋势）
```
database, browser, operating system, privacy, regulation, quantum, linux,
open source, programming language, startup, security, encryption
```

### GitHub 搜索维度（已验证25维）
```
agent+ai, mcp, coding+agent, video+generation, computer-use,
context+optimization, robot+ai, reverse+api, multi-agent+orchestrat,
agent+security, edge+inference, observability+tracing, open+source+llm,
rag+knowledge+graph, ai+chip+hardware, devops+agent, database+storage,
frontend+framework, rust+tool, golang+framework, developer+tool+cli,
security+tool+vulnerability, wasm+webassembly, browser+extension,
open+source+alternative, programming+language+compiler, kubernetes+cloud,
embedded+iot, privacy+tool+self-hosted, local+inference+engine+llm
```

## 注意事项

- 每个 `execute_code` 控制在 10-13 个 API 请求内，避免 GitHub burst rate limit
- HN topstories 和 newest 各拉 50-100 条，客户端过滤比 Algolia 搜索更实时
- 网页提取用 `urllib + ssl.CERT_NONE`，URL 优先用已知能通的
- 优先拉取 README 而非网页（更稳定、更有信息量）
- 刷星号过滤用 `is_spam()` 函数（HTML 语言 + 低星 = 跳过）
