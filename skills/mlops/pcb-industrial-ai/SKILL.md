---
name: pcb-industrial-ai
description: "PCB 工业 AI：IPC线宽/DFM/DRC/SPICE/设计闭环。画板子→仿真→发现问题→自动修复。"
triggers:
  - IPC线宽计算 / 走线宽度 / 载流
  - DFM检查 / 制造可行性 / DRC门控
  - 去耦电容距离 / bypass cap
  - 硬门控导出 / gate check
  - 工业AI PCB 升级
  - kicad-mcp-bridge industrial_ai
  - JLCPCB制程能力 / PCB厂规则
  - 工业协议桥接 / Modbus / OPC UA
  - SPICE仿真 / 设备诊断
---

# PCB Industrial AI 模块

**位置**: `D:/Hermes/kicad-mcp-bridge/industrial_ai/`
**状态**: ✅ v4.0 — 设计验证闭环 + 68 工具全链路（2026-07-28）

## 概述

从三个 GitHub 项目学到的工程精华，以纯 Python 模块形式集成到 kicad-mcp-bridge 中。

- **pcbflow** (NijoP, MIT) → IPC-2221 线宽公式 + 硬门控 + DFM RuleSet
- **OpenPCB** (yuanmk26) → Schema-first 分阶段设计理念
- **kicad-ai-assistant** (toandeptrai16zz) → AI DRC 去耦电容检查

## 模块

### ipc.py — IPC 线宽求解器

```python
from industrial_ai import ipc
r = ipc.recommend(2.0)   # → width=0.86mm
r = ipc.recommend(10.0)  # → width=7.91mm, needs_plane=True
```

核心公式: `I = k · ΔT^0.44 · A^0.725` (IPC-2221B §6.2)

### dfm.py — DFM/DRC 检查器

支持 JLCPCB / PCBWay 工厂。去耦电容距离 ≤2mm OK, 2-4mm 警告, >4mm FAIL。

### gates.py — 硬门控系统

状态层级: BLOCKED → EMPTY → FAIL → WARN → PASS。所有门 PASS + 审批才出 Gerber。

## 模板库

| 模板 | 元件数 | 描述 |
|------|--------|------|
| `stm32f103_minimal` | 20 | STM32F103C8T6 最小系统 |
| `esp32_minimal` | 24 | ESP32-WROOM-32 + CH340G |
| `arduino_nano` | 22 | ATmega328P Nano 兼容板 |
| `usb_uart_ch340g` | 12 | CH340G USB 转串口模块 |

### 封装命名陷阱

KiCad 用横杠 `-` 不是下划线 `_`：✅ `USB_Micro-B_Molex-105017-0001`

## 设计验证闭环 (closed_loop.py)

**这是核心**。`D:/Hermes/industrial-protocols-bridge/closed_loop.py` — 模板生成后自动运行。

流程：
```
模板→SPICE DC分析→IPC-2221线宽校验→去耦电容距离检查→门控→修复命令
```

### 验证结果（实测）

| 模板 | 状态 | 问题 | 类型 |
|------|------|------|------|
| stm32f103_minimal | ❌ FAIL | 4 | C3/C4/C5/C6 距 U1 >4mm |
| esp32_minimal | ✅ PASS | 0 | — |
| arduino_nano | ✅ PASS | 0 | — |
| usb_uart_ch340g | ✅ PASS | 0 | — |

### 集成到模板生成

`kicad_generate_from_template` 第11步自动调用 `closed_loop_verify()`，返回包含 `design_verify` 和 `fix_commands` 字段。
下次 MCP server 重启后生效。

### MCP 工具

- `design_verify(template)` — 独立调用闭环验证，返回问题列表+修复命令

## 工业协议桥接（扩展）

`D:/Hermes/industrial-protocols-bridge/` — 37 个 MCP 工具。详见 [[industrial-protocols-bridge]]。

| 模块 | 工具数 | 功能 |
|------|--------|------|
| Modbus TCP | 9 | 连接/读线圈/读寄存器/写/设备扫描 |
| OPC UA | 6 | 连接/读写节点/浏览/发现端点 |
| SPICE 仿真 | 3 | 网表生成/DC分析/仿真门控检查 |
| 设备标签 | 4 | 5种模板/地址解析/量纲转换/写前校验 |
| 写安全 | 2 | preview→token→confirm，防重放+审计 |
| 诊断告警 | 2 | 趋势记录/阈值告警(HH/H/L/LL)/故障建议 |
| 多设备编排 | 4 | 设备组/批量轮询/在线状态 |
| 告警推送 | 3 | 告警队列/分级/确认机制 |
| 配方管理 | 4 | 工况参数(低速/正常/高速/停机)/差异对比 |

核心模块：`tag_engine.py` / `write_safety.py` / `diagnostics.py` / `spice_engine.py`

## 工具总数

- kicad-mcp-bridge: 31 工具
- industrial-protocols-bridge: 37 工具
- **总计: 68 工具**

## 升级路线

| 阶段 | 内容 | 状态 |
|------|------|------|
| 一期 | 模板库 4 个（STM32/ESP32/Nano/USB-UART） | ✅ |
| 二期 | SPICE DC分析 + 网表生成 | ✅ |
| 三期 | **设计验证闭环**：仿真→IPC→DFM→修复命令 | ✅ v4.0 |
| 扩展 | 工业协议桥接（Modbus/OPC UA/标签/安全/诊断/编排/配方） | ✅ 37工具 |
| 待攻关 | 原理图智能匹配 / 自动布局优化 / 信号完整性SI/PI | 📋 |
