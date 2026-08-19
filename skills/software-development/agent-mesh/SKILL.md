---
name: agent-mesh
description: Agent 调度网格：所有 Agent 协作模式 + 委托工具速查（Claude Code/Codex/OpenCode/Hermes 子Agent）+ 编排决策树，一个入口全搞定
version: 3.1.0
triggers:
  - 多 Agent 编排
  - 并行 Agent
  - Agent 调度
  - 委托任务
  - 子 Agent
  - delegate
  - Claude Code / Codex / OpenCode
  - 微 Agent 协作
  - 复杂任务拆分
  - Agent Kanban
  - Confidence 路由
  - Fusion 分歧
---

# Agent Mesh — Agent 调度网格

所有 Agent 协作的决策中心：Hermes 子 Agent + 外部 CLI Agent（Claude Code/Codex/OpenCode）+ Micro-Agent 协作模式。

## 一、快速决策树

```
任务到了 → 评估难度：
  │
  ├─ 简单（读文件/搜代码/单步操作）
  │   → 直接执行，不派 Agent
  │
  ├─ 中等（代码审查/研究/多文件改动）
  │   → delegate_task（leaf Agent）
  │      · toolsets=["terminal","file"] 或 ["terminal","file","web"]
  │      · 预算 3-5 轮
  │
  ├─ 复杂（多步骤并行/需要不同视角）
  │   → Workflows 模式（流水线角色分工）
  │      或 Competing 模式（多方案对比）
  │      或 ReMoM 模式（多方向探索→合约收敛）
  │
  ├─ 外部 CLI Agent（需要 Claude Code/Codex/OpenCode）
  │   → 见"外部 Agent 速查"章节
  │
  ├─ 需要可信交付（产出导向 + 自动验证）
  │   → Trusted Workflow 模式（章节九）
  │      Plan Agent 拆分 → 并行执行 → Validator 验证 → 人工审批关键点
  │
  ├─ 需要并行+自动合并（多 Agent 改同一代码库）
  │   → Auto-Merge Pipeline（章节十）
  │      各自 worktree → 冲突检测 → 自动合并 → 门禁 → 交付
  │
  └─ 质量要求极高
      → Ratings 并行质检 + Fusion 分歧升级
```

## 二、Hermes 子 Agent 协作模式

### Split-Merge（审查、研究）
Lead → 拆 N 个子任务 → N Worker 并行 → Lead 合并 → Validator 验证

### Pipeline（构建→测试→部署）
Worker A → Worker B（依赖 A）→ Worker C（依赖 B）

### Competing（多方案对比）
Worker A: 方案1 → Worker B: 方案2 → Lead 对比选优

### Worker 角色 + 工具集

| 角色 | 适用 | toolsets | 预算 |
|------|------|----------|------|
| scout | 扫描文件、快速检查 | terminal, file | 2K |
| builder | 代码生成、实现 | terminal, file, web | 8K |
| reviewer | 代码审查、bug 发现 | terminal, file | 4K |
| tester | 测试执行、QA | terminal, file | 3K |
| researcher | Web 研究、文档分析 | web | 5K |
| validator | 结果验证、事实检查 | terminal, file | 2K |

### 委托规范（最重要！）

子 Agent 不知道背后目的。必须传入：
- 文件路径、错误信息、约束条件
- 上下文富集：不只是"检查bug"，而是"准备合入生产，检查认证逻辑、DB迁移、API兼容"
- 输出格式显式：告诉 Agent 返回什么

## 三、Micro-Agent 协作模式（5 种）

借鉴 vLLM Semantic Router，不换大模型，靠协作击败前沿模型。

### 1. Confidence Routing（信心路由）
简单活给弱模型，硬骨头才上大模型。先评估难度 1-10，低分走 leaf Agent，高分走 orchestrator。

### 2. Ratings（并行质检）
N 个 Agent 生成候选方案（N≤3），M 个 reviewer 打分 1-10（M≤2），取最高分。最高分 < 7 时升级到 Fusion。

### 3. ReMoM（广度+合约）
3 个 Agent 并行探索官方文档/GitHub/社区，按"合约"格式返回，主 Agent 合并去重。

### 4. Fusion（分歧即信号）
2-3 个 Agent 并行，一致=高置信度直接用，分歧=标记需人工判断或深度分析。**不在 Agent 层强行收敛。**

### 5. Workflows（角色+预算）
Scout → Reviewer → Tester → Lead 流水线，每角色固定预算，总成本低于单个 Agent 死磕。

### 组合 Recipe

"高质量代码生成"：Confidence 路由 → ReMoM（研究型）或 Workflows（实现型）→ Ratings 质检 → Fusion（分歧时升级）

## 四、外部 CLI Agent 速查

### Claude Code（Anthropic）

```bash
# 简单任务：print mode
claude -p "Add error handling to API" --allowedTools "Read,Edit" --max-turns 10

# 长任务：tmux 交互
tmux new-session -d -s ctask -x 140 -y 40
tmux send-keys -t ctask 'claude -p "Refactor auth" --max-turns 15' Enter

# PR 审查
git diff main...feature | claude -p "Review for bugs and security" --max-turns 1
```

### Codex（OpenAI）

```bash
# 必须 git repo！必须 pty=true！
codex exec "Fix issue #42" --full-auto --max-turns 10
```

### OpenCode

```bash
# one-shot
opencode run "Add retry logic to API"

# 交互
opencode -c  # 继续上次会话
# 退出用 Ctrl+C（写 \x03），不是 /exit
```

**选择原则**：Claude Code（功能最全）→ OpenCode（开源免费）→ Codex（OpenAI 生态）→ Hermes delegate_task（原生集成）

## 五、v0.18 新增：后台委托 + 扇出

来自 OnlyTerp 优化指南 Part 8。

### 后台委托（v0.17+）
```python
delegate_task(goal="Deep-dive the competitor's pricing page", background=True)
```
你继续聊天，结果完成时自动注入对话。适合研究、审计、监控类独立任务。

### 后台扇出（v0.18）
并行派多个子 Agent，全部完成后一次性注入结果：
```python
delegate_task(
    tasks=[
        {"goal": "Audit src/auth for the token-refresh bug"},
        {"goal": "Audit src/billing for the same pattern"},
        {"goal": "Check upstream issues for known reports"},
    ],
    background=True,
)
```

选择原则：
- **前台** — 下一步依赖结果时才用
- **后台** — 研究、审计、监控，不想干等
- **Kanban** — 任务需跨重启存活或涉及人工介入

## 六、编码 Agent 编排（Part 18）

Hermes 的杀手级能力不是你写代码，而是你从手机/Telegram/Kanban 调度 Claude Code、Codex、Gemini CLI、OpenCode。

| Agent | 擅长 | 触发场景 |
|-------|------|----------|
| Claude Code | 大型重构、PR 审查、测试 | 质量要求最高，预算充足 |
| Codex (OpenAI) | 快速反馈、bug 修复 | OpenAI 生态，sandbox 安全 |
| Gemini CLI | 100 万上下文扫库 | 全库分析、多模态 |
| OpenCode | Kimi/GLM 便宜跑 | 预算敏感，开源 |
| Aider | 精准 git 编辑 | 最小 token 足迹 |

编排模式：
```bash
# Claude Code print mode（首选，80% 任务）
claude -p "Refactor src/auth to use the new JWT helper" --allowedTools "Read,Edit" --max-turns 10

# 多 Agent 串行
Claude Code 写代码 → Codex 写测试 → Gemini CLI 扫全库一致性 → Hermes 审查合入
```

## 七、MoA 专家组（Part 26）

v0.18 把多模型专家组变成了可选择的"虚拟模型"，跟 Claude/GPT 平级。

```yaml
moa:
  presets:
    my-council:
      references:
        - anthropic/claude-opus-4.7
        - openai/gpt-5.5
        - xai/grok-4.3
      aggregator: anthropic/claude-opus-4.7
```

使用：
- `/model my-council` — 持久切换
- `/moa <prompt>` — 一次性问专家组

何时用：高价值决策、难推理问题、审查别人的方案
何时不用：日常循环、便宜批量活、延迟敏感的

成本约 4 倍，别设成默认。

## 八、Agent Kanban

| 列 | 含义 | 离开条件 |
|----|------|----------|
| Backlog | 候选工作项 | 验收标准已写 |
| Ready | 已塑形可分配 | 所有者+分支已分配 |
| Running | Agent 正在工作 | 有产物和变更文件 |
| Review | 完成待审查 | 测试+diff+安全检查通过 |
| Blocked | 需外部输入 | 有阻塞者和下一步行动 |
| Merged | 已合入主线 | PR 已合或 main 已更新 |
| Archived | 不再相关 | 原因已记录 |

## 六、安全级联（所有 Agent 调用必经）

借鉴 LUCID 的透明决策级联：

```
Shield（安全护盾）→ 检查已知危险操作，命中则硬拦截（exit 2）
  ↓ 未命中
Exploit（利用已知）→ 有没有已验证的成功模式？直接复用
  ↓ 无匹配
Goal-seek（目标搜索）→ 用已验证的"世界模型"朝向目标推进
  ↓ 无路径
Curiosity（好奇心探索）→ 尝试新方案，验证后升级到 Exploit 层
```

## 九、Trusted Workflow（可信工作流）— v3.0 新增

借鉴 openworker + approving：子 Agent 的输出必须过验证门槛才能交付。

### 核心概念：信任边界在决策点

不在每一步都审批（太慢），只在**关键决策节点**设门槛：
- 输出会对外产生副作用时（发消息、改线上配置）
- 多个子 Agent 输出需要合并时
- 发现冲突无法自动解决时

### 信任链模型

```
Agent A 执行 → 输出产物
  ↓
Validator Agent B 验证（自动）
  ├─ 通过 → 产物进入合并队列
  ├─ 不确定 → 标记待人工审批（附置信度 + 理由）
  └─ 失败 → 退回 A 重新执行（附具体问题描述）
```

### 验证规则定义

| 验证项 | 自动/人工 | 阈值 |
|--------|----------|------|
| 构建通过 | 自动 | 必须通过 |
| 测试通过 | 自动 | 必须通过 |
| 无安全漏洞 | 自动 | 必须通过 |
| 代码风格一致 | 自动 | 允许小偏差 |
| 逻辑正确性 | 人工 | 高价值决策时 |
| 架构影响 | 人工 | 涉及公共接口变更 |

### 沙箱执行

每个子 Agent 在独立 worktree 中运行，不影响主分支：
```bash
git worktree add /tmp/agent-A main
# Agent A 在 /tmp/agent-A 中工作
# 验证通过 → 合并回 main
# 失败 → 删除 worktree，不影响任何东西
```

### 产出导向原则（借鉴 openworker）

子 Agent 不返回"分析报告"，返回**可交付的工作产物**：
- ✗ "发现 3 个性能问题，建议优化数据库查询"
- ✓ "已优化 3 个数据库查询，性能提升 40%，测试全部通过，PR 已创建"

## 十、Auto-Merge Pipeline（自动合并管线）— v3.0 新增

借鉴 sigbound：并行 Agent 的瓶颈不是并行执行，而是冲突解决。

### 问题

- 两个 Agent 编辑同一文件 → 手动合并耗时
- 独立改动合并后编译失败 → 花几小时修 build
- sigbound 发现：工程师 30-50% 并行时间花在冲突解决上

### 自动合并流程

```
任务拆分（Plan Agent）
  ↓
├─ Agent 1 (独立 worktree) → 产物 A
├─ Agent 2 (独立 worktree) → 产物 B
└─ Agent 3 (独立 worktree) → 产物 C
  ↓
冲突检测 → 3 种情况：
  ├─ 无冲突 → 并行合并 → 过门禁 → 交付
  ├─ 简单冲突 → 模型自动解决 → 过门禁 → 交付
  └─ 复杂冲突 → 标记不确定点 → 人工审批 → 合并
```

### 合并门禁（必须全部通过）

```
1. Build  → 编译通过
2. Test   → 测试套件全绿
3. Lint   → 代码风格一致
4. Diff   → 变更范围在预期内
5. Safety → 无 secrets/危险操作
```

### 冲突解决策略

| 冲突类型 | 策略 | 不回退？ |
|----------|------|----------|
| 不同文件 | 直接合并 | 安全 |
| 同文件不同区域 | 直接合并 | 安全 |
| 同文件同区域 | 模型分析意图，合并 | 模型不确定→人工 |
| 语义冲突 | 跑测试验证 | 测试失败→回退 |

**黄金法则**：不确定时标记出来，不要猜测。宁可多标记一个人工审批，也不要静默引入 bug。

## 十一、组合 Recipe（v3.0 更新）

### "可信并行编码"

```
Confidence 路由（评估任务难度）
  ↓
Plan Agent 拆分任务 + 定义验证规则
  ↓
并行 Agent（各自 worktree + 沙箱）
  ↓
Auto-Merge Pipeline（冲突检测 + 自动合并）
  ↓
Validator 验证（自动门禁）
  ↓ 通过
人工审批（仅关键决策点）
  ↓
交付（单一分支，编译通过，测试全绿）
```

### "产出导向研究"

```
研究需求 → 不是"搜一下 AI Agent 趋势"，而是"产出一份 500 字趋势报告 + 5 个可落地方案"
  ↓
ReMoM 模式并行搜集
  ↓
Validator 验证（数据来源可追溯？结论有依据？）
  ↓
交付：报告 + 方案 + 验证记录
```

## 十二、嵌套子 Agent（v3.1 新增）— 借鉴 Claude Code v2.1.219

Claude Code v2.1.219 将子 Agent 嵌套深度从 1 提升到 3。这改变了 Agent 编排的基本假设。

### 深度模型

```
Depth 0: 主 Agent（你）
  ↓
Depth 1: Worker Agent（拆分任务）
  ↓ 发现子任务需要更细粒度拆分
Depth 2: Sub-Worker Agent（再拆分）
  ↓ 发现某个文件需要专门审查
Depth 3: Micro Agent（单文件审查）

默认最大深度 3，可调整。
```

### 何时启用嵌套

| 场景 | 深度 | 原因 |
|------|------|------|
| 简单 CRUD | 1 | 不需要子任务再拆分 |
| 多模块重构 | 2 | 模块级 Agent → 文件级 Agent |
| 大型迁移 | 3 | 系统级 → 模块级 → 文件级 → 审查 |
| 代码库审计 | 2 | 目录级 → 文件级 |

### 嵌套控制

- Hermes 当前 `max_spawn_depth=1`（子 Agent 不能再委托）
- 需要深度嵌套时，在 `config.yaml` 中调整：
  ```yaml
  delegation:
    max_spawn_depth: 3  # 默认 1
    orchestrator_enabled: true  # 允许 orchestrator 角色
  ```

### 嵌套风险

- 深度每增加 1 层，总成本约增加 2-3x（每个子 Agent 有独立的上下文）
- 深度 3 的任务建议总预算 ≥ 50K token
- 子 Agent 不知道上层上下文 → 必须显式传递约束

## 十三、Workflow 规模控制（v3.1 新增）— 借鉴 Claude Code workflowSizeGuideline

Claude Code v2.1.219 引入 `workflowSizeGuideline`，默认"中等（<15 Agent）"。

### 规模准则

| 规模 | Agent 数 | 适用 | 风险 |
|------|----------|------|------|
| 小型 | <5 | 单模块改动、小重构 | 遗漏边界 |
| 中型（默认）| <15 | 多模块、常规项目 | 协调开销可控 |
| 大型 | <30 | 全库迁移、大型审计 | 冲突概率高 |
| 无限制 | ∞ | 不推荐 | 容易失控 |

### 实践原则

- 超过 10 个并行 Agent → 必须用 Auto-Merge Pipeline（章节十）
- 超过 20 个 → 分批执行，每批 8-10 个
- 每增加 1 个 Agent，冲突概率约增加 15-20%
- 85% 的任务用 5 个以内 Agent 足够

## 十四、网络沙箱（v3.1 新增）— 借鉴 Claude Code sandbox.network.strictAllowlist

Claude Code v2.1.219 新增 `sandbox.network.strictAllowlist`：子 Agent 只能访问白名单域名。

### 沙箱级别

| 级别 | 网络权限 | 适用 |
|------|----------|------|
| strict | 仅 allowlist 域名 | 子 Agent 执行不受信代码 |
| default | 同主 Agent | 常规任务 |
| open | 无限制 | 需要任意 API 调用的研究任务 |

### Allowlist 示例

```yaml
sandbox:
  network:
    strict_allowlist:
      - "api.github.com"
      - "pypi.org"
      - "registry.npmjs.org"
    # 子 Agent 不能访问其他任何域名
```

### 自动规则

- 子 Agent 执行 `terminal` 命令时，如果涉及 `curl`/`wget`/pip install，自动检查目标域名
- 不在白名单 → 提示用户审批，不自动执行
- 安全等级高的子 Agent（如运行用户提供的代码）→ 默认 strict 模式

- `references/claude-code-full.md` — Claude Code 完整 CLI 参考（flags/settings/hooks/MCP）
- `references/codex-full.md` — Codex 完整参考
- `references/opencode-full.md` — OpenCode 完整参考
