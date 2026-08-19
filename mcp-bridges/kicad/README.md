# KiCad MCP Bridge v1.0

AI Agent 操控 KiCad 完整 EDA 流水线的 MCP 桥接器。

**架构**: `AI Agent → MCP Server (stdio) → pcbnew Python API → KiCad 工程文件`

**流水线**: `原理图设计 → PCB布局 → 布线/敷铜 → DRC检查 → Gerber/BOM制造出片`

灵感来自 s7-mcp-bridge（PLC）和 tia-portal-mcp（TIA Portal）——同样的三层桥接模式。

## 快速开始

```bash
# 1. 安装 KiCad 10.0+
# 2. 启动 MCP server
python server.py

# 3. 测试
echo '{"jsonrpc":"2.0","id":1,"method":"initialize"}' | python server.py
```

## 可用工具 (27个)

### 项目管理 (4)
| 工具 | 说明 |
|------|------|
| `kicad_status` | 检查 KiCad/pcbnew 是否可用 |
| `kicad_create_project` | 创建新项目 (.kicad_pro + .kicad_sch + .kicad_pcb) |
| `kicad_open_project` | 打开已有 PCB 文件 |
| `kicad_save` | 保存当前 PCB |

### 原理图设计 (4) 🆕
| 工具 | 说明 |
|------|------|
| `kicad_schematic_add_symbol` | 添加元件符号 (sexpr 直接操作 .kicad_sch) |
| `kicad_schematic_add_wire` | 添加连线 |
| `kicad_schematic_list_symbols` | 列出所有符号 |
| `kicad_annotate` | 自动标注位号 |

### PCB 布局 (4)
| 工具 | 说明 |
|------|------|
| `kicad_set_board_outline` | 设置板框尺寸 (Edge.Cuts) |
| `kicad_place_footprint` | 放置单个封装 |
| `kicad_batch_place` | 批量放置多个元件 🆕 |
| `kicad_list_footprints` | 搜索可用封装 |

### 布线与过孔 (4)
| 工具 | 说明 |
|------|------|
| `kicad_add_track` | 添加走线 |
| `kicad_add_via` | 添加过孔 |
| `kicad_add_zone` | 添加敷铜区域 |
| `kicad_add_diff_pair` | 差分对走线 (USB/HDMI/Ethernet) 🆕 |

### 查询与规则 (5)
| 工具 | 说明 |
|------|------|
| `kicad_get_board_info` | PCB 尺寸/层数/元件数 |
| `kicad_list_nets` | 列出所有网络 |
| `kicad_list_components` | 列出所有元件 |
| `kicad_find_footprint_pads` | 查找元件焊盘坐标 |
| `kicad_add_net_class` | 设置网络类规则 |

### 制造出片 (4) 🆕
| 工具 | 说明 |
|------|------|
| `kicad_export_gerber` | 导出 Gerber (铜层+阻焊+丝印+钢网+Edge.Cuts) |
| `kicad_export_drill` | 导出钻孔文件 |
| `kicad_export_bom` | 导出 BOM 物料清单 (CSV) |
| `kicad_export_3d` | 导出 3D STEP 模型 |

### 检查与标注 (2)
| 工具 | 说明 |
|------|------|
| `kicad_run_drc` | 运行 DRC 检查 |
| `kicad_add_text` | 添加丝印文字 |

## 完整工作流

```
1. kicad_create_project              → 创建项目
2. kicad_schematic_add_symbol x N    → 原理图设计
3. kicad_schematic_add_wire x N       → 连线
4. kicad_annotate                     → 自动标注
5. kicad_set_board_outline            → 设置板框
6. kicad_batch_place                  → 批量放置元件
7. kicad_find_footprint_pads          → 查焊盘
8. kicad_add_track / add_diff_pair    → 布线
9. kicad_add_zone                     → GND 敷铜
10. kicad_run_drc                     → 检查
11. kicad_export_gerber               → Gerber 出片
12. kicad_export_drill                → 钻孔文件
13. kicad_export_bom                  → BOM 清单
14. kicad_export_3d                   → 3D 导出
```

## Hermes 接入

config.yaml 的 `mcp_servers.kicad`:
```yaml
mcp_servers:
  kicad:
    command: "C:/Program Files/KiCad/10.0/bin/python.exe"  # KiCad 自带的 Python！
    args:
      - D:/Hermes/kicad-mcp-bridge/server.py
    timeout: 60
```

## 设计原理

KiCad 自带完整的 Python API（`pcbnew` 模块），可以：
- 创建/修改 PCB 文件
- 放置和编辑元件
- 布线、敷铜、差分对
- DRC 检查
- 导出 Gerber、钻孔、BOM、3D STEP

原理图操作通过直接读写 .kicad_sch sexpr 文件实现，无需 eeschema API。

本 bridge 把这些 API 包装成 MCP 工具，让 AI Agent 用自然语言驱动完整 EDA 流水线。
