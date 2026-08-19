---
name: industrial-protocols-bridge
description: "工业协议 MCP 桥接器：Modbus + OPC UA + SPICE 仿真。37 工具对标西门子全栈。"
triggers:
  - Modbus / OPC UA / 工业协议 / PLC 通信
  - SPICE 仿真 / 电路验证 / 网表生成
  - 设备标签映射 / 写安全 / 告警推送
  - 配方管理 / 工况切换 / 多设备编排
  - 工业 AI 升级 / 工控协议桥接
---

# 工业协议 MCP 桥接器

**位置**: `D:/Hermes/industrial-protocols-bridge/`
**状态**: ✅ v2.0，37 个 MCP 工具（2026-07-28）

## 概述

对标西门子 `s7-mcp-bridge` + `tia-portal-mcp`，复刻三层桥接模式：

```
AI Agent → MCP Server (Python stdio) → Modbus TCP / OPC UA → 工业硬件
```

在西门子基础上额外增加：SPICE 仿真、设备标签映射、写安全、诊断告警、多设备编排、告警推送、配方管理。

## 工具矩阵（37 工具）

| 模块 | 文件 | 工具数 |
|------|------|--------|
| Modbus TCP | server.py | 9 |
| OPC UA | server.py | 6 |
| SPICE 仿真 | spice_engine.py | 3 |
| 设备标签 | tag_engine.py | 4 |
| 写安全 | write_safety.py | 2 |
| 诊断告警 | diagnostics.py | 2 |
| 多设备编排 | orchestrator.py | 4 |
| 告警推送 | alarm_recipes.py | 3 |
| 配方管理 | alarm_recipes.py | 4 |

## 安装

```bash
uv pip install pymodbus asyncua --python "D:/Hermes/hermes-agent/.venv/Scripts/python.exe"
```

config.yaml 已注册为 `mcp_servers.industrial`。

## 关键设计决策

- 纯 Python，零外部二进制依赖（SPICE 不用 ngspice）
- 写安全对标西门子三步确认，token 一次性使用防重放
- 5 种预置设备模板，地址自动解析为人类可读标签
- 4 套预置配方（低速/正常/高速/停机），支持差异对比

## 生态

加上 [[kicad-mcp-bridge]] 31 工具，共 68 工具。详见 [[工业AI-Agent升级路线]]。
