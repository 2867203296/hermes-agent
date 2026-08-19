---
name: claude-code-internals
description: Claude Code内核剖析：514K行TS架构、工具设计、上下文管理、权限治理.
triggers:
  - Claude Code / 架构
  - Agent harness / 工具设计
  - 权限治理 / 上下文管理
---

# Claude Code 内核剖析

借鉴 claude-harness (102⭐) 对 514,587 行 TypeScript 的深度分析。

## 架构全景

```
Claude Code = 终端 AI 编码 Agent

514K 行 TypeScript
1,902 个源文件
35 个模块

编译型 CLI 工具（非解释型，性能优先）
```

## 核心设计哲学

```
"模型提出行动，harness 验证、授权、执行、记录、返回观察。"

模型只管"建议做什么"
harness 管"能不能做、怎么做、做完了汇报什么"
```

## 五大子系统

### 1. 工具系统（Tool System）
```
Claude Code 的工具不是简单的函数调用：

- 工具注册：每个工具有 schema + 描述 + 权限级别
- 工具发现：LLM 根据上下文动态选择工具
- 工具沙箱：高风险操作需确认
- 批量工具调用：多个工具可并行执行

对 Hermes 启示：
→ Hermes 也有类似架构（MCP tools + computer_use）
→ 可以学 Claude Code 的"工具权限分级"机制
```

### 2. 上下文管理（Context Management）
```
512K 上下文窗口的使用策略：

- 系统 prompt（固定，可缓存）
- 项目上下文（AGENTS.md/CLAUDE.md）
- 对话历史（滑动窗口，旧的被压缩）
- 代码库索引（智能选择相关文件注入）

关键创新：不是把所有代码塞进上下文
而是只注入"当前任务相关的代码"
```

### 3. 权限治理（Permission Governance）
```
四级权限模型：

allow：总是允许（读文件、搜索代码）
ask：每次询问（写文件、执行命令）
deny：总是拒绝（rm -rf /、修改 .git）
workspace：仅限项目目录内

Hermes 对应：
→ smart approval + agent-governance 的硬门控
```

### 4. 记忆系统
```
- 短期：对话上下文
- 中期：项目级 CLAUDE.md（类似 AGENTS.md）
- 长期：用户偏好（存储在 ~/.claude/）

Hermes 的 7 层记忆更强大！
但 Claude Code 的简洁性值得借鉴。
```

### 5. 多 Agent 协作
```
- 主 Agent：理解任务、拆解、分配
- 子 Agent：独立执行子任务（沙箱隔离）
- 结果汇聚：主 Agent 汇总验证

对应 Hermes：delegate_task
```

## 可借鉴的设计模式

| Claude Code 特性 | Hermes 可以学 |
|-----------------|--------------|
| 工具权限分级 | agent-governance 硬门控 |
| 项目级 CLAUDE.md | .hermes/project-config.md |
| 代码库智能索引 | codegraph-index 技能 |
| 对话压缩策略 | context-engine 技能 |
| 批量并行工具调用 | delegate_task tasks 数组 |
