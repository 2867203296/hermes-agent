---
name: coding-agent-comparison
description: "五大 AI 编程 Agent 框架横向对比：Claude Code / Codex CLI / OpenCode / Hermes / OpenClaw，含架构选型建议"
version: 1.0.0
triggers:
  - 对比 AI 编程工具
  - 选型 AI coding agent
  - 了解 Hermes 竞争对手
  - Claude Code vs Codex vs OpenCode
  - 架构选型决策
  - AGI 世界感知
  - world model
  - ARC-AGI
  - Agent 演进方向
---

# AI 编程 Agent 框架对比

> 来源：用户整理的深度笔记 `AI_Coding_Agent_Frameworks_Notes.md`

## 五大框架一览

| 框架 | Stars | 核心定位 | 独特优势 | 最佳场景 |
|------|-------|----------|----------|----------|
| **Claude Code** | 134k+ | 终端编程智能体 | 代码感知强，SWE-bench 第一(87.6%) | 复杂项目开发、自动化 Code Review |
| **Codex CLI** | 94k+ | 轻量级终端编程 | 零设置、沙箱安全、Cloud 任务 | ChatGPT 用户上手、安全敏感工作 |
| **OpenCode** | 160k+ | 开源通用编程 | 模型自由(75+)、LSP、双智能体 | 多模型切换、隐私敏感、团队协作 |
| **Hermes** | 204k+ | 自我进化的个人 AI | **唯一学习回路**、跨平台网关、技能自动生成 | 长期陪伴、跨平台自动化、AI 研究 |
| **OpenClaw** | 开源 | 本地优先个人助手 | Coding Agent 技能、22+ 通道 | 全栈个人助手、远程开发、IoT |

## Hermes 的核心差异化优势

### 1. 学习回路（唯一）
- 完成困难任务后**自动写 Skill** 到 SQLite，跨会话持久化
- **FTS5 全文搜索**回忆，无需 RAG 基础设施
- **GEPA 自我进化**（ICLR 2026 Oral）：读执行轨迹→分析失败→DSPy 改进提示
- 竞争对手（Claude Code / Codex / OpenCode）均**无此能力**

### 2. 多平台消息网关（20+ 平台）
- 同一进程服务：CLI / Telegram / Discord / Slack / WhatsApp / Signal / iMessage / Matrix / Feishu / DingTalk / WeChat / QQ 等
- 跨平台对话连续：Telegram 聊一半切终端继续

### 3. 子智能体委托
- `delegate_task` 隔离子智能体并行工作
- `execute_code` 通过 RPC 折叠多步管线为单次推理

### 4. 6 种终端后端
- Local / Docker / SSH / Singularity / Modal / Daytona
- 支持 $5 VPS 到 GPU 集群

## 可借鉴的竞争特性

### 从 Claude Code
- **代码库感知**：修改前自动阅读上下文。Hermes 可更主动在编辑前做 search_files
- **ultrareview**：独立审查会话。可用 `delegate_task` 模拟

### 从 Codex CLI
- **安全沙箱模式**：全自动模式禁网+沙箱+Git 保护。Hermes 已有 approvals.mode 和 YOLO

### 从 OpenCode
- **Build/Plan 双智能体**：规划智能体只读不修改。可用 delegate_task(role='leaf') 先规划后执行
- **LSP 感知**：语言服务器提供精确类型/引用。Hermes 暂无，但可通过 tree-sitter 或 LSP tool 补充
- **细粒度权限**：bash/read/edit/glob/grep 逐项控制。Hermes 可按 toolset 粒度控制

### 从 OpenClaw
- **Coding Agent 技能**：自主规划→执行→自纠错闭环。可整合到 agent-orchestration 技能
- **ClawHub 技能市场**：可安装即用。Hermes 有 `hermes skills install`

## 架构选型建议

| 需求 | 推荐 |
|------|------|
| 最强单兵编程能力 | Claude Code |
| ChatGPT 生态 + 安全 | Codex CLI |
| 模型自由 + 开源社区 | OpenCode |
| **长期陪伴 + 自我进化** | **Hermes** |
| 本地优先全栈助手 | OpenClaw |

## 对 Hermes 的改进建议

1. **强化 Plan 模式**：利用 delegate_task 实现 "先规划后执行"
2. **代码库索引**：预建代码结构图谱（参考 codegraph-index 技能）
3. **独立审查子智能体**：仿 ultrareview，delegate_task 做 Code Review
4. **失败自纠错闭环**：参考 OpenClaw Coding Agent，测试失败后自动分析修复

## AGI 世界感知：LLM 的盲区

2026 年 ARC-AGI-3 基准暴露了所有前沿 LLM 的根本缺陷：

| 选手 | 成绩 |
|------|------|
| **人类** | **100%** |
| GPT-5.4 | 0.26% |
| Gemini 3.1 Pro | 0.37% |
| Opus 4.6 | 0.25% |
| Grok-4 | **0.00%** |

ARC-AGI-3 要求 Agent 在**从未见过的回合制游戏**中自主探索、推断目标、建模动态、规划行动。LLM 几乎全败——证明"知识背诵"≠"世界感知"。

### 新范式：Perception → World Model → Planning

两个 GitHub 项目代表了新方向：

**cognition-engine** (jazmiahenry, 2026-04) — 四阶段纯算法管道：
1. Perception（视觉分割+目标追踪）
2. World Model（符号规则归纳）
3. MCTS Planning（蒙特卡洛搜索）
4. Metacognition（认知反思，世界模型失效时自适应）

**LUCID** (AnwarDebes, 2026-06-28) — 玻璃盒子Agent：
- 纯 NumPy + CPU，零 LLM
- 人类可读的世界模型：`ACTION1: disp=(-4,0)` = 向上
- 在线学习安全护盾：绝不重复致命动作（数学证明）
- 每步可审计的决策轨迹

### 对 Hermes 的启发
- **缺什么**：无显式 World Model，工具调用缺少"从环境反馈学习"的闭环
- **可做什么**：借鉴 ARC-AGI 管道的 Perception→World Model→Planning 架构
- **护城河**：学习回路（Skill 自动创建 + GEPA 进化）恰好是竞品最缺的——用到"世界感知"方向上是巨大优势

## Computer Use：Agent 长出桌面视觉

让 Agent 看见和控制真实桌面的务实路线：

| 项目 | Stars | 说明 |
|------|-------|------|
| **surf** (e2b-dev) | 818 | OpenAI 虚拟桌面 Agent |
| **macOS26/Agent** | 511 | Mac 桌面 Agent，Swift 原生 |
| **usecomputer** | 305 | 通用桌面自动化 CLI（Zig） |
| **windows-computer-use-mcp** | 22 | Windows 专用，22 MCP 工具（截图/OCR/点击/键盘/UI 检查） |
| **uiacli** | 2 | Windows UI Automation，desktop 版 browser-use |
| **computer-control-agents** | 7 | 学术综述：指令式计算机控制、GUI 自动化 |

> Windows 用户重点：`windows-computer-use-mcp` 直接可接入 MCP，提供截图、OCR、点击、键盘、UI 检查等 22 个工具。

### 对 Hermes 的改进建议（续）

5. **接入 Computer Use**：通过 MCP 集成 `windows-computer-use-mcp`，让 Hermes 获得桌面视觉+操作能力
6. **World Model 实验**：用小游戏环境验证 Perception→World Model→Planning 管道

## 相关技能

- [[agent-orchestration]] — 多 Agent 编排
- [[hermes-agent]] — Hermes 配置与扩展
- [[codegraph-index]] — 代码库结构索引
- [[superpowers-workflow]] — 全自动开发流水线

## 参考文件
- `references/arc-agi-research.md` — ARC-AGI-3 调研细节（仓库列表、README 摘要、网络注意事项）
