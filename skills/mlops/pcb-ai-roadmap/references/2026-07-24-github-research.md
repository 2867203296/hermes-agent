# PCB AI 项目调研详情 — 2026-07-24

## pcbflow (NijoP/pcbflow, 3⭐, MIT)

**核心理念**：PCB Flow 是一个 workspace + 方法，不是可执行程序。在 VS Code 里打开，AI 读仓库里的指令帮你设计 PCB。

**工作流**：需求 spec → 原理图生成 → 元件放置 → 布线 → 检查
每阶段 AI 干活，人到决策点时介入确认。

**特点**：支持 EasyEDA + KiCad，和任何 AI coding agent 配合。覆盖所有设计检查。

## OpenPCB (yuanmk26/OpenPCB, 1⭐)

**核心理念**：Schema-first + State-centered + Workflow-driven
不把 PCB 设计当成一个大 prompt 一次性完成，而是显式建模为分阶段 Agent 系统。

**当前 MVP 范围**：仅需求阶段
- 自然语言 → RequirementSpec 结构化提取
- 关键缺失字段识别
- planner 驱动的下一步决策
- orchestrator 驱动的 agent 主循环

**设计原则**（最值得借鉴）：
- 尽量使用显式状态，而不是隐式 prompt 状态
- 尽量使用结构化 schema，而不是大段自由文本
- 尽量使用阶段式 workflow，而不是单体式生成
- 优先实现小而稳定的自动化，而不是大而脆弱的自动化

**路线图**：
- Phase 1：需求提取与补问闭环
- Phase 2：板卡架构生成
- Phase 3：原理图规划与中间产物生成
- Phase 4：工具接入、规则校验与布局支持

## kicad-ai-assistant (toandeptrai16zz/kicad-ai-assistant, 0⭐)

**核心理念**：KiCad 插件，直接在编辑器里和 AI 对话

**能力**：
1. 多 API 支持（Gemini, DeepSeek, Groq, OpenAI）
2. 原理图分析：读 .kicad_sch，审查元件列表，警告缺上拉/下拉电阻
3. PCB Layout 分析：统计 Track/Via/Layer/Zone，建议层数，检测缺 bypass 电容
4. 交互式分析：点一个元件/Track，AI 解释作用并检查是否达标
5. Auto-Fix：点按钮自动放大不达标的电源线宽

**关键代码路径**：通过 pcbnew Python API 直接操作 KiCad 布局

## Siemens PLC 项目（已有 skill 覆盖）

### s7-mcp-bridge (cadugrillo/s7-mcp-bridge, 20⭐)
- Node.js MCP server → PLC 内置 JSON-RPC API
- 23 工具：读写标签、浏览 DB、CPU 控制、报警、诊断、备份

### tia-portal-mcp (Czarnak/tia-portal-mcp, 20⭐)
- .NET 8 MCP stdio → .NET Framework 4.8 Worker → TIA Portal Openness API
- 双进程架构解决 Framework 兼容问题
- 10 MCP Tool → 25 Worker 操作
- 写安全机制：preview→safetyToken→confirm→apply，一次性 token + stateHash 校验

## 对 kicad-mcp-bridge 的可借鉴点

1. **OpenPCB 的分阶段 pipeline**：需求→架构→原理图→布局，每阶段结构化输出
2. **kicad-ai-assistant 的 Auto-Fix**：scan→diagnose→fix 闭环
3. **tia-portal-mcp 的 write safety**：preview_batch → safetyToken → apply 三件套
4. **pcbflow 的 human-in-the-loop**：AI 干活+人确认，不是全自动
