# ARC-AGI-3 世界感知调研细节

> 2026-06-29 GitHub 调研 | 完整仓库列表与 README 摘要

## ARC-AGI-3 基准

比赛：https://www.kaggle.com/competitions/arc-prize-2026-arc-agi-3
SDK：https://github.com/arcprize/ARC-AGI-3-Agents

Agent 被丢进从未见过的回合制游戏，无说明，必须自己探索、推断目标、建模动态、规划行动。

### LLM 成绩（全部 <1%）

- GPT-5.4: 0.26%
- Gemini 3.1 Pro: 0.37%
- Opus 4.6: 0.25%
- Grok-4: 0.00%
- 人类: 100%

## 关键仓库

### cognition-engine
- 仓库：https://github.com/jazmiahenry/cognition-engine
- 时间：2026-04-15
- 语言：Python
- 架构：Perception → World Model → MCTS Planning → Metacognition
- 纯算法，无神经网络/LLM
- Perception：连通分量分割 + 跨帧目标追踪
- World Model：从状态转移中符号规则归纳
- MCTS：层次先验 + 仿真集成
- Metacognition：世界模型失效时自适应切换

### LUCID
- 仓库：https://github.com/AnwarDebes/lucid
- 时间：2026-06-28
- 语言：Python（纯 NumPy + CPU）
- 架构：安全护盾 → 利用 → 目标搜索(BFS) → 好奇心探索
- 人类可读世界模型
- 在线学习安全护盾（论文命题1：绝不重复致命动作）
- 每步可审计决策轨迹
- 完成 2/25 公开关卡，RHAE 0.083%
- 完整 README 摘要：`references/lucid-readme-full.md`

### arc-agi-3-agent
- 仓库：https://github.com/AnwitaDPillai/arc-agi-3-agent
- 时间：2026-06-06

## Computer Use 仓库

| 仓库 | Stars | 说明 |
|------|-------|------|
| e2b-dev/surf | 818 | OpenAI 虚拟桌面 Agent |
| macOS26/Agent | 511 | Mac 桌面 Agent (Swift) |
| remorses/usecomputer | 305 | 通用桌面自动化 CLI (Zig) |
| sandraschi/windows-computer-use-mcp | 22 | Windows 22 MCP 工具 |
| amitse/uiacli | 2 | Windows UI Automation |
| NeverBeLazyG/gemini-pc-use | 8 | Gemini 2.5 Computer-Use |
| sagerpascal/computer-control-agents | 7 | 学术综述 |
| qdore/application-use | 6 | macOS 应用自动化 (Go) |
| mazamaka/ai_desktop_agent | 2 | Claude Computer Use API |
| deepanmpc/COWORK_AGENT_DESKTOP_AUTOMATION | 1 | macOS 多模态 Agent |

## 网络注意事项

- api.github.com：直连可用（搜索 API 有时返回空，用 gh CLI 替代）
- raw.githubusercontent.com：DNS 被污染，用 ghfast.top 镜像 ✅ 已验证
  ```
  curl -s "https://ghfast.top/https://raw.githubusercontent.com/{owner}/{repo}/main/README.md"
  ```
- ghfast.top 延迟 ~2s，稳定可用
