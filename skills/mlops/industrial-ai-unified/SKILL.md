---
name: industrial-ai-unified
description: 工业AI统一方案：PLC桥接+协议+数字孪生+边缘推理.
triggers:
  - 工业 AI / 工控
  - PLC / Modbus / OPC UA
  - 西门子 / TIA Portal
  - 边缘计算 / TinyML
---

# Industrial AI Unified

合并 industrial-ai-mcp + industrial-ai-siemens-mcp + industrial-protocols-bridge。

## 核心能力

通过 MCP 协议让 AI Agent 直接操控工业设备：

```
AI Agent → MCP Bridge → 工控设备
              ├── Siemens S7 PLC
              ├── Modbus 设备
              ├── OPC UA 服务器
              └── SPICE 仿真
```

## 协议支持

| 协议 | 用途 | 状态 |
|------|------|------|
| Modbus | 通用工业通信 | ✅ |
| OPC UA | 现代工业互联 | ✅ |
| S7 | 西门子 PLC | ✅ |
| SPICE | 电路仿真 | ✅ |

## 工具矩阵

37 个 MCP 工具：设备读写、标签管理、仿真控制、诊断告警。

## 安全

```
所有写操作：confirm 确认
生产设备：默认只读
关键操作：人工审批
```

## 边缘 AI

```
TinyML：2-bit 量化跑在 Cortex-M3
边缘推理：本地运行，不上云
工业协议：GPIO/UART/MQTT 一等公民
```

## 三层桥接模式

```
L1 协议适配层 → 统一数据模型
L2 语义理解层 → AI 理解工业语义
L3 安全控制层 → 权限+审计+回滚
```
