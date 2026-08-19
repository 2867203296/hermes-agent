---
name: adaptive-intelligence
description: 自适应学习系统：自主学习→决策轨迹→自动记忆→模式进化——从失败中学习，从成功中固化，持续进化
version: 2.0.0
triggers:
  - 遇到不熟悉的工具/MCP
  - 学习新技术
  - 工具调用失败
  - 策略切换
  - 用户纠偏
  - 会话总结
  - 自动记忆
  - 元认知触发
---

# Adaptive Intelligence — 自适应学习系统

将四个独立的学习/记忆机制打通：自主学习 → 决策轨迹记录 → 自动记忆捕获 → 模式进化为技能。

## 一、决策树

```
事件发生 →
  │
  ├─ 工具调用失败
  │   ├─ 第1次 → 重试
  │   ├─ 第3次同一失败 → Metacognition 触发 → 切换策略 → 记录 Decision Trace
  │   └─ 第5次无进展 → 标记死胡同 → 回退 → 记录教训
  │
  ├─ 用户纠偏
  │   └─ 连续2次同一点 → 立即写 memory → 永久生效
  │
  ├─ 不熟悉的工具
  │   └─ Self-Learning 流程 → 学成归纳为技能
  │
  ├─ 任务成功完成（5+ 工具调用）
  │   └─ tool-self-improvement：固化为 skill + 记录 pitfall
  │
  ├─ 重要输出前
  │   └─ self-reflection-loop：事实检查 → 逻辑检查 → 多视角辩论
  │
  ├─ 识别到用户风险/重复错误
  │   └─ proactive-accountability：主动提出、给建议不给指令
  │
  └─ 会话结束
      └─ Auto-Memory 捕获 → 提取模式 → 3次出现 → 升级为 Skill
```

## 二、自主学习（Self-Learning）

遇到不熟悉的工具/MCP/库时：

1. 先查本地 `D:\Hermes\skills\` 是否已有
2. 搜官方文档 + GitHub
3. 归纳为 SKILL.md（含触发词、环境、用法、注意事项）
4. 实际验证一次
5. 汇报结果

**国内网络降级**：web_search 不可用时，Python urllib + GitHub API 直连 + ghfast.top 镜像。

## 三、决策轨迹（Decision Trace）

每次失败/策略切换记录：

```
[TIMESTAMP] [PHASE]
TRIGGER: 触发原因
DECISION: 选择了什么
ALTERNATIVES: 放弃的方案
RESULT: success|failure|partial
LESSON: 一句话教训
```

### Metacognition 触发规则

| 条件 | 动作 |
|------|------|
| 同一工具同一参数连败 3 次 | 暂停，分析根因，切换策略 |
| 同一方向 5 次无进展 | 标记死胡同，回退 |
| 用户连续 2 次纠偏同一点 | 写 memory，永久生效 |
| 任务超 10 步未完成 | 检查循环，简化目标 |

## 四、自动记忆（Auto-Memory）

会话中持续观察 → 结束时光总结 → 下次启动时注入。

### 流水线

```
PostToolUse Hook: 记录每个工具调用
Stop Hook: 提取关键学习（新命令、修复、模式、坑）
下次启动: 注入最近学习
```

### "第三次法则"

同一模式在 3+ 会话中出现 → 必须固化为可复用技能，而非仅仅记录。

## 五、模式进化（Instinct → Skill）

借鉴 ECC 的本能模型：

- **Instinct**（原子行为）：触发词 + 动作 + 置信度评分
- **Cluster**（聚类）：相关 Instinct 聚合
- **Skill**（技能）：验证过的模式集群，可跨会话复用

置信度：
- 0.3 — 尝试性
- 0.5 — 中等
- 0.7 — 强（自动应用）
- 0.9 — 核心行为

置信度上升：重复观察到 + 用户不纠正
置信度下降：用户纠偏 + 长期未观察 + 矛盾证据出现

## 六、与现有系统的联动

- 失败 → Decision Trace → 教训进 memory → 重复 3 次 → 升为 Skill
- Agent 调用前 → 过 Safety Shield → 失败 → Decision Trace
- 自主学习 → 归纳 Skill → 写入 memory
- Fusion 分歧 → 写入 Decision Trace → 升级到用户决策
