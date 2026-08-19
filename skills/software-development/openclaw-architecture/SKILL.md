---
name: openclaw-architecture
description: OpenClaw架构：平台无关AI助手、385k⭐、多通道、插件系统.
triggers:
  - OpenClaw / 架构
  - 多平台 Agent
  - Harness 理论
---

# OpenClaw 架构深度

385k⭐，TypeScript，"任何 OS，任何平台"。

## 核心理念

```
OpenClaw = 个人 AI 助手运行时

不是"一个聊天机器人"
而是"你的 AI 助手基础设施"

可以在 CLI/TUI/Web/Telegram/Discord 等任何平台运行
同一套逻辑，不同入口
```

## Harness 理论

```
OpenClaw 优化指南 (OnlyTerp, 374⭐) 的核心洞察：

Agent = 10% 模型 + 90% Harness

Harness 包括：
- 上下文预算管理
- 记忆纪律
- 工具权限
- 编排策略
- 反馈循环
```

## 架构特点

```
插件系统：像 VSCode 一样可扩展
多通道：CLI / TUI / Web / Telegram / Discord / Slack
MCP 支持：原生 Model Context Protocol
技能系统：可复用的能力单元
记忆系统：跨会话持久化
```

## 与 Hermes 的关系

```
Hermes 是基于 OpenClaw 构建的！

OpenClaw = Agent 运行时（引擎）
Hermes   = Agent 实例（管家角色 + 知识体系）

就像：
Chromium = OpenClaw
Edge/Chrome = 各个 Agent 实例
```

## 可借鉴的优化策略

### 1. 上下文预算
```
每次会话设定 token 预算
超过 70% 准备交接
关键信息存记忆，不依赖上下文
```

### 2. 记忆分层
```
L1: 会话内（上下文窗口）
L2: 会话间（短期记忆，SQLite）
L3: 跨项目（长期记忆，向量数据库）
```

### 3. 模型分层
```
简单任务 → 便宜模型（Haiku/lite）
复杂任务 → 强模型（Sonnet/Opus）
验证 → 独立模型交叉检查
```

## Hermes 已经实现但可增强的

```
✓ 7层记忆（比 OpenClaw 更强大）
✓ MCP 集成
✓ 技能系统
✓ 多模型分层

可改进：
→ 更智能的上下文预算管理
→ 自动交接触发机制
→ Harness 自我诊断
```
