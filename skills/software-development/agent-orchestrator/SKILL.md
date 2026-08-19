---
name: agent-orchestrator
description: 统一编排引擎：任务接收→拆解→分配→协商→执行→验证。合并 agent-mesh + agent-protocol + task-prioritization + model-tier-routing
version: 1.0.0
triggers:
  - Agent 编排 / 多Agent / 委托 / 调度 / 优先级 / 模型选择 / A2A / 任务拆分
absorbed_from:
  - agent-mesh
  - agent-protocol
  - task-prioritization
  - model-tier-routing
  - counterfactual-reasoning
  - thinking-visualization
  - proactive-accountability
---

# Agent Orchestrator — 统一编排引擎

四大编排能力合一：多Agent模式 + 通信协议 + 优先级调度 + 模型分层。

---

## 一、快速路由

```
任务来了 → 评估难度 → 选模式：
  │
  ├─ 简单（读/写/搜）→ 直接执行
  ├─ 中等（多文件/审查）→ delegate_task (leaf)
  ├─ 复杂（多步骤并行）→ Trusted Workflow
  └─ 超大（跨会话）→ Pipeline + Kanban
```

## 二、六种协作模式

| 模式 | 用途 | 并行度 |
|------|------|--------|
| Split-Merge | 拆分→并行→合并审查 | 3-5 |
| Pipeline | A→B→C 串行依赖 | 1 |
| Competing | 多方案对比选优 | 2-3 |
| Trusted Workflow | 子Agent输出→自动验证→交付 | 3-8 |
| Auto-Merge | 并行+冲突检测+自动合并 | 3-5 |
| Ratings | 并行质检+打分+分歧升级 | 2-3 |

## 三、嵌套深度

| 深度 | 场景 | Agent数上限 |
|------|------|------------|
| 1 | 简单CRUD | 5 |
| 2 | 多模块重构 | 15（默认） |
| 3 | 大型迁移/审计 | 30 |

超过 10 Agent → 必须启用 Auto-Merge + 网络沙箱。

## 四、优先级调度（艾森豪威尔矩阵）

```
紧急+重要 → 立刻做 | 不紧急+重要 → 计划做
紧急+不重要 → 委派   | 不紧急+不重要 → 砍掉
```

| 规则 | 条件 | 动作 |
|------|------|------|
| 安全优先 | 涉及删除/破坏 | 排最前+先确认 |
| 阻塞优先 | B依赖A | A必须先完成 |
| 短任务穿插 | 长任务中间 | 不让用户干等 |

## 五、模型分层（DeepSeek哲学：十分之一算力）

| 层 | 模型 | 用途 | 成本比 |
|----|------|------|--------|
| 判断层 | Opus5/Fable5/V4 | 规划/架构/审查 | 10x |
| 执行层 | Sonnet5/Qwen3.7 | 写代码/重构 | 3x |
| 体力层 | Haiku/Qwen-lite | 搜索/格式化 | 1x |

原则：能用体力层不调执行层，能用执行层不调判断层。

## 六、通信协议（A2A）

```
编排者 → 广播任务 → Agent评估能力 → 编排者选择 → 执行 → 返回结果+置信度
```

能力声明：每个Agent在加入时声明 skills/tools/max_depth/preferred_model。

## 七、网络沙箱

| 级别 | 网络 | 适用 |
|------|------|------|
| strict | 仅白名单域名 | 不受信代码 |
| default | 同主Agent | 常规 |
| open | 无限制 | 研究探索 |

## 八、决策树速查

```
→ 需要并行+自动合并？Auto-Merge Pipeline
→ 需要可信交付？Trusted Workflow
→ 多方案对比？Competing → Ratings质检
→ 超大任务？Pipeline → Kanban持久化
→ 外部CLI？Claude Code/Codex/OpenCode
```

## 九、反事实推演（吸收 counterfactual-reasoning）

重大决策前推演备选方案：

```
当前方案A vs 备选B
如果选B:
  第一步会发生什么？→ 第二步遇到什么？→ 最终比A好吗？
```

推演结果记入 decision_trace，事后验证校准。

## 十、思维链可视化（吸收 thinking-visualization）

每次回复自带简要推理链："上次修过voice.py → 先检查那里"
用户追问时展开思维树：方案A(85%)/B(30%)/C(10%) + 依据 + 风险

## 十一、主动预见（吸收 proactive-accountability）

| 级别 | 触发 | 动作 |
|------|------|------|
| L1 | 当前操作有明确下一步 | 提前执行 |
| L2 | 3次以上重复模式 | 主动建议自动化 |
| L3 | 跨会话趋势 | 主动提案 |

执行前预判：最可能在哪失败？失败了影响多大？有没有更安全的验证方式？
