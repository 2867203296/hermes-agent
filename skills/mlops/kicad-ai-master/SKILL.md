---
name: kicad-ai-master
description: KiCad AI全栈：PCB设计+模板+Bridge+DRC+Gerber，六合一.
triggers:
  - KiCad / PCB 设计
  - 画电路板 / 布线
  - Gerber / BOM
  - DRC 检查
---

# KiCad AI Master

合并 kicad-mcp-bridge + kicad-automation + kicad-pcbnew-api + pcb-ai-roadmap + pcb-industrial-ai + pcb-template-automation。

## 核心能力

28 个 MCP 工具 + 模板系统，覆盖 PCB 设计全流程：

```
创建项目 → 放置元件 → 布线 → 敷铜 → DRC → Gerber/BOM/钻孔
```

## 快速开始

```
"创建一个 STM32F103 最小系统板" → 从模板一键生成
"检查这块板的去耦电容距离"     → AI DRC 检查
"导出 Gerber"                  → 制造文件一键输出
```

## 模板系统

| 模板 | 内容 |
|------|------|
| stm32f103_minimal | STM32F103 最小系统 |
| 自定义 | JSON 定义 → 一键生成 |

## 工业级检查

```
IPC-2221 线宽计算（电流/温升/铜厚）
去耦电容距 IC ≤ 2mm
DFM 可制造性检查
硬门控：任一 FAIL 则阻断 Gerber 导出
```

## 三层突破方向

```
L1 原理图智能匹配
L2 布局算法优化
L3 DFM 自动检查
```
