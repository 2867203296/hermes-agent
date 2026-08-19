---
name: coding-assistant-comparison
description: 编码助手对比：Claude Code/Codex/CodeBuddy/WorkBuddy/OpenCode.
triggers:
  - CodeBuddy / WorkBuddy
  - 编码助手对比
  - 选 Agent 工具
---

# 编码助手全对比

## 五款主流工具

| | Claude Code | Codex CLI | CodeBuddy | WorkBuddy | OpenCode |
|------|-----------|----------|----------|----------|----------|
| 开发商 | Anthropic | OpenAI | 社区 | 社区 | 社区 |
| 模型 | Claude | GPT | 多模型 | 多模型 | 多模型 |
| 定位 | 通用编码 | 通用编码 | 快速原型 | 工作流 | 开源替代 |
| 特色 | 最强代码理解 | 多模态 | 一键生成 | 任务编排 | 完全开源 |
| 价格 | $20/月 | $20/月 | 免费 | 免费 | 免费 |

## CodeBuddy

```
定位：快速生成项目原型

特点：
- 一句话生成完整项目（前端+后端+数据库）
- 适合 MVP 快速验证
- 内置模板（博客/电商/管理系统）

缺点：
- 深度不够（复杂逻辑容易出错）
- 不适合大型项目维护
```

## WorkBuddy

```
定位：工作流自动化 Agent

特点：
- 不只是写代码，还能操作各种 SaaS 工具
- 连接 Jira/GitHub/Slack/Google Docs
- 自动化日常开发流程（issue→PR→review→deploy）
- "If This Then That" 模式

缺点：
- 依赖第三方 API 集成
- 灵活性不如通用 Agent
```

## 选型建议

```
快速原型/MVP    → CodeBuddy
日常编码        → Claude Code（最强）
多模态/OpenAI   → Codex CLI
完全免费/自托管 → OpenCode
工作流自动化    → WorkBuddy
全能管家        → Hermes（你已经在用）
```

## 共同趋势

```
1. 从"补全代码"到"自主完成任务"
2. 从"单文件编辑"到"全项目理解"
3. 从"只写代码"到"操作一切工具"
4. 从"被动响应"到"主动建议"
5. Agent harness 比模型本身更重要
```
