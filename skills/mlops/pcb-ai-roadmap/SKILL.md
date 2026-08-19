---
name: pcb-ai-roadmap
description: "PCB AI 升级路线图：原理图智能匹配、布局算法优化、DFM 检查三层突破方向。GitHub 调研成果 + 实现方案。"
triggers:
  - PCB AI 升级
  - 工业AI 下一步
  - kicad-mcp-bridge 改进
  - 自动布线优化
  - DFM 检查
  - 原理图自动生成
  - 画板子智能化
---

# PCB AI 升级路线图

> 2026-07-24 调研，基于 kicad-mcp-bridge v1.0（27 工具）

## 当前状态

kicad-mcp-bridge 能一键画板子但很机械：原理图需手动放元件、布线是简单直线、只有 DRC 没有 DFM。

## GitHub 调研收获

| 项目 | 仓库 | ⭐ | 学什么 |
|------|------|-----|--------|
| pcbflow | NijoP/pcbflow | 3 | AI 驱动完整工作流：需求→原理图→布局→布线→检查 |
| OpenPCB | yuanmk26/OpenPCB | 1 | Schema-first 架构：结构化 spec 再生成，分阶段 pipeline |
| kicad-ai-assistant | toandeptrai16zz | 0 | KiCad 插件：AI DRC、Auto-Fix 线宽 |
| s7-mcp-bridge | cadugrillo | 20 | 西门子 PLC MCP 桥接，write safety 机制 |
| tia-portal-mcp | Czarnak | 20 | 双进程架构桥接 .NET Framework 4.8 API |

## 三层突破方向

### 第一层：原理图智能匹配

**目标**：输入"STM32F103 最小系统，USB 供电，带 SWD"→自动生成原理图

**方案**：借鉴 OpenPCB 的 Schema-first 流水线
```
自然语言需求 → RequirementSpec（结构化需求）
  → constraint_completion（补全缺失：电压、引脚映射等）
  → ArchitecturePlan（MCU + 外设 + 电源 + 接口拓扑）
  → SchematicPlan（元件清单 + 连接关系）
  → kicad_schematic_add_symbol + kicad_schematic_add_wire（生成）
```

**关键**：不搞 prompt 一次性生成。每个阶段 AI 输出结构化数据，人确认后进入下一阶段。

### 第二层：布局算法优化

**目标**：AI 扫描 PCB 找问题并自动修复

**方案**：借鉴 kicad-ai-assistant 的 scan→diagnose→fix 模式
- `kicad_analyze_layout`：扫描当前 PCB，输出诊断报告（线宽问题、EMC 问题、热问题）
- `kicad_auto_fix`：对可自动修复的问题批量修（线宽调整、加过孔、加 bypass 电容）
- 不可自动修复的标红给工程师决策

**检查项**：
- 电源线宽是否匹配电流（IPC-2221 标准）
- 关键 IC 附近是否有 bypass 电容
- 差分对长度匹配
- 晶振布局是否靠近 MCU
- 模拟/数字地是否分离

### 第三层：DFM 可制造性检查

**目标**：检查设计能否被板厂正常生产

**机会**：开源界目前空白，先做有先发优势。

**新增工具**：`kicad_check_dfm`
- 丝印不盖焊盘
- 元件间最小间距（按封装尺寸）
- 板边距（元件/走线距板边 ≥0.5mm）
- Mark 点（SMD 板需至少 2 个对角光学定位点）
- 测试点覆盖率
- V-Cut / 邮票孔设计检查

## 实现优先级

1. 先做 DFM（开源空白，最容易出成果）
2. 再做布局优化（有 kicad-ai-assistant 参考）
3. 最后做原理图智能匹配（最复杂，依赖 OpenPCB 成熟度）

详见 `references/` 下的调研原文和架构参考。
