---
name: kicad-mcp-bridge
description: AI Agent 操控 KiCad PCB 设计的 MCP 桥接器。28 个工具 + 模板系统，覆盖项目创建、元件放置、布线、敷铜、DRC 检查、Gerber/BOM/钻孔制造出片。含 STM32F103 最小系统模板。
triggers:
  - PCB设计 / 画电路板 / 原理图 / layout
  - KiCad / 电子设计自动化
  - AI 辅助硬件设计 / AI画PCB
  - 工业AI + 电子设计
  - 模板生成PCB / 一键出板
  - STM32 最小系统 / 开发板
---
---
# KiCad MCP Bridge v1.1

## KiCad 10 API 兼容 (2026-07-23 验证)

所有 gerber Set* 统一 hasattr 包裹。兼容方法：
- `SetPlotFrameRef/SetSketchPadLineWidth/SetAutoScale/SetScale/SetMirror/SetUseGerberAttributes` → hasattr 检查
- `board.GetDrawings()` → `GetDrawings() if hasattr else Drawings()`
- DRC_ENGINE → kicad-cli 替代
- 改 server.py 后杀旧进程（MCP 自动重连）

**模板验证 OK**: stm32f103_minimal 一键出板（21元件/25走线/9Gerber/4钻孔/42BOM）

用 AI Agent 操控 KiCad 完成完整 EDA 流水线。架构与西门子工业 AI 两个项目同源：
`AI Agent → MCP Server (stdio) → pcbnew Python API / sexpr → KiCad 工程文件`

**v1.1 新增**: 模板系统(`kicad_generate_from_template`)。v1.0→v1.1: 27→28 工具，KiCad 10 全链路验证通过。

## 概述

## 项目位置

`D:/Hermes/kicad-mcp-bridge/`
- `server.py` — MCP stdio server（27 个工具）
- `gateway.json` — Hermes MCP gateway 配置
- `README.md` — 完整文档

## 工具分类 (34个)

### 项目管理 (4)
kicad_status / kicad_create_project / kicad_open_project / kicad_save

### 原理图设计 (4)
kicad_schematic_add_symbol / kicad_schematic_add_wire / kicad_schematic_list_symbols / kicad_annotate

### PCB 布局 (4)
kicad_set_board_outline / kicad_place_footprint / kicad_batch_place / kicad_list_footprints

### 布线与过孔 (4)
kicad_add_track / kicad_add_via / kicad_add_zone / kicad_add_diff_pair

### 批量操作 (3) 🆕 v1.2
借鉴 eda-agent 的 primitives 设计思路，一次 IPC 提交 N 个操作，避免 N 次单独调用：
- kicad_batch_track — 批量走线 [{net_name, x1, y1, x2, y2, layer?, width?}, ...]
- kicad_batch_via — 批量过孔 [{x, y, diameter?, drill?, net_name?}, ...]
- kicad_batch_zone — 批量敷铜 [{x, y, width, height, net_name?, layer?}, ...]

### 经典电路块 (3) 🆕 v1.2
借鉴 eda-agent 的 `design_add_circuit_block` 模式，一键生成标准电路模块：
- kicad_add_usb_diff_pair — USB 差分对走线 + AC 耦合电容 + 串联电阻
- kicad_add_decoupling — 去耦电容组（100nF + 10μF），靠近 IC 电源引脚放置
- kicad_add_crystal_osc — 晶振电路（XTAL + 2×负载电容 + 1M反馈电阻）

### 查询与规则 (5)
kicad_get_board_info / kicad_list_nets / kicad_list_components / kicad_find_footprint_pads / kicad_add_net_class

### 制造出片 (4)
kicad_export_gerber / kicad_export_drill / kicad_export_bom / kicad_export_3d

### 检查与标注 (2)
kicad_run_drc / kicad_add_text

### 模板生成 (1)
kicad_generate_from_template — JSON 模板 → 一键出板（创建→放置→布线→敷铜→DRC→Gerber→BOM→钻孔）

## 使用方法

### 前提
1. 安装 KiCad 10.0+（国内用清华镜像）
2. **pcbnew 只在 KiCad 自带的 Python 中可用，不是 pip 包**

### Hermes 配置

config.yaml 的 `mcp_servers.kicad` 必须用 KiCad 的 Python：

```yaml
mcp_servers:
  kicad:
    command: "C:/Program Files/KiCad/10.0/bin/python.exe"  # ← KiCad 自带 Python！
    args:
      - D:/Hermes/kicad-mcp-bridge/server.py
    timeout: 60
    connect_timeout: 30
```

### 完整流水线对话示例

```
用户: 帮我设计一个STM32最小系统板，50x30mm双层板
Hermes:
  1. kicad_create_project "STM32_Min"  → 创建项目
  2. kicad_schematic_add_symbol x N     → 放MCU、电容、晶振、排针
  3. kicad_schematic_add_wire x N       → 连线
  4. kicad_annotate                      → 自动标注位号
  5. kicad_set_board_outline 50 30       → 板框
  6. kicad_batch_place                  → 批量放置
  7. kicad_add_track / kicad_add_diff_pair  → 布线（USB用差分对）
  8. kicad_add_zone GND                  → 敷铜
  9. kicad_run_drc                      → 检查
  10. kicad_export_gerber               → 出片
  11. kicad_export_bom                  → 物料清单
```

## 架构原理

### PCB 操作
KiCad 自带完整的 `pcbnew` Python 模块，可直接操作 PCB 文件的每一个对象。

### 原理图操作
直接读写 `.kicad_sch` sexpr 文件，无需 eeschema API。添加符号时生成合法的 symbol sexpr 块插入。

### 制造出片
Gerber → `PLOT_CONTROLLER`，钻孔 → `EXCELLON_WRITER`，BOM → 遍历 Footprints 统计。

### 差分对
计算方向向量 → 垂直偏移 → 两条等长平行走线。

## 与西门子工业 AI 的对比

| 项目 | 目标 | API 层 | MCP 层 | 工具数 |
|------|------|--------|--------|--------|
| s7-mcp-bridge | S7-1500 PLC | JSON-RPC | Node.js | 23 |
| tia-portal-mcp | TIA Portal V21 | Openness .NET | C# stdio | 10→25 |
| **kicad-mcp-bridge** | **KiCad** | **pcbnew+sexpr** | **Python stdio** | **27** |

## 后续扩展方向

- 阻抗计算器
- 自动布线算法
- 多页原理图支持
- Git 版本控制集成
- 一键生成制板文件包 (ZIP)

## 故障排查

### Gateway 里看不到 kicad 工具

最常见原因：config.yaml 的 command 用了系统 Python 而不是 KiCad 的 Python。
修改 config.yaml 后执行 `/mcp reload` 或重启 Hermes。

### 原理图符号不显示

确认符号库名正确（用 KiCad GUI 的 Symbol Editor 查库名）。语法：`LibName:SymbolName`。
