# 2026-07-24 GitHub 调研：PCB AI 三层突破

## 调研项目

### pcbflow (NijoP/pcbflow, 3⭐, MIT)
AI 驱动完整 PCB 工作流：需求→原理图→布局→布线→检查。12 阶段，每阶段有 checkpoint，人就确认。

**核心技术借鉴**:
- `pcbflow/ipc.py` — IPC-2221 线宽求解器: `I = k · ΔT^0.44 · A^0.725`
- `pcbflow/dfm.py` — 数据驱动 RuleSet: JLCPCB 制程能力表
- `pcbflow/gates.py` — 硬门控: BLOCKED→EMPTY→FAIL→WARN→PASS，export 拒绝 unless 全 PASS + 人工审批
- `pcbflow/routing_rules.py` — 每条规则带 $cite 来源

### OpenPCB (yuanmk26/OpenPCB, 1⭐)
Schema-first PCB 设计 agent 框架。核心思想: 先建 RequirementSpec → 补全约束 → 生成架构计划 → 验证 → 导出。

**核心技术借鉴**:
- `domain/` — PCB 领域模型与 schema
- `planner/` — 下一步动作决策（不硬编码流程）
- `workflows/` — 分阶段 requirement→architecture→schematic
- 设计原则: Schema-first, State-centered, Workflow-driven, Human-in-the-loop

### kicad-ai-assistant (toandeptrai16zz/kicad-ai-assistant, 0⭐)
KiCad 插件，多 API 支持（Gemini/DeepSeek/Groq/OpenAI）。

**核心技术借鉴**:
- AI DRC: 检查 IC 附近是否有 bypass 电容（100nF）
- Auto-Fix: 自动加宽不满足载流的电源走线
- schematic 分析: 读 .kicad_sch，查缺 pull-up/down
- PCB layout 分析: 统计 tracks/vias/layers/zones

## 实现成果 (2026-07-24)

已在 kicad-mcp-bridge 中新增 `industrial_ai/` 模块:

### ipc.py — IPC-2221/2152 线宽计算
- `trace_width_mm(current_a)` — 给定电流返回最小线宽
- `ipc2152_width_mm()` — 路由引擎宽度驱动
- `recommend(current_a)` — 完整建议（线宽+过孔数+是否需铺铜）
- `via_ampacity(drill_mm)` — 过孔载流表
- `fab_limits("JLCPCB")` — 工厂制程能力

### dfm.py — DFM/DRC 制造可行性检查
- `check_track_width()` — 线宽符合制程能力
- `check_via()` — 过孔参数（钻径+焊盘+环宽）
- `check_bypass_cap_proximity()` — AI DRC 去耦电容距离
- `ai_drc_batch()` — 批量 DFM 检查
- 支持 JLCPCB / PCBWay 工厂

### gates.py — 硬门控系统
- `gate_schematic_audit()` — ERC 审查门
- `gate_drc_check()` — DRC 审查门（0 error 硬性要求）
- `gate_dfm_check()` — DFM 制造可行性门
- `gate_ipc_width_check()` — IPC 线宽门
- `gate_bypass_cap_check()` — 去耦电容门
- `full_gate_check()` — 全流程门控 → 可导出判断

### 新增 4 个 MCP 工具
- `kicad_ipc_trace_width` — IPC 线宽计算
- `kicad_run_gate_check` — 硬门控全流程
- `kicad_check_bypass_caps` — AI DRC 去耦电容
- `kicad_find_similar_projects` — GitHub 搜参考项目

工具总计: 27(原有) + 4(新增) = 31

## 验证结果

```
2.0A → 0.8595mm   (走线可行)
5.0A → 3.0419mm   (走线可行)
10.0A → 7.9135mm  (需铺铜)
线宽 0.10mm: FAIL (JLCPCB 安全底限 0.15mm)
电容距 1mm: ok    (≤2mm 优秀)
电容距 5mm: fail  (>4mm 不通过)
门控: ERC 0 err + DRC 0 err + 人工审批 → 可导出 ✅
```

## 下一步

### 已实现 ✅
- IPC-2221 线宽自动计算
- DFM 制造可行性检查（JLCPCB/PCBWay）
- 硬门控系统（全 PASS + 审批才出 Gerber）
- AI DRC 去耦电容距离检查

### 待攻关 🔭
- 原理图智能匹配（OpenPCB schema-first 流水线）
- 自动布局优化算法（particle swarm / simulated annealing）
- 信号完整性（SI/PI 仿真集成）
