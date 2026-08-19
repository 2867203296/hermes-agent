---
name: pcb-template-automation
description: 模板驱动的 PCB 自动生成：JSON 定义电路模板→一键生成完整项目（布局+布线+敷铜+DRC+Gerber/BOM/钻孔出片）。扩展方式为新增 JSON 模板文件。
triggers:
  - PCB自动生成 / 一键出板 / 模板化PCB
  - STM32最小系统 / ESP32开发板 / Arduino扩展板
  - 从描述生成电路板
  - 新增电路模板
---

# PCB 模板自动生成

## 概述

用 JSON 模板定义电路板，`kicad_generate_from_template` 一键走完全流程。模板 = 板规格 + 元件清单 + 连接规则 + 敷铜区域。

**流水线**：创建项目→设板框→批量放置→自动布线→敷铜→DRC→导出 Gerber/BOM/钻孔

## 模板格式

`D:/Hermes/kicad-mcp-bridge/templates/<name>.json`：

```json
{
  "name": "模板名称",
  "description": "一句话描述",
  "board": {"width": 50, "height": 50, "layers": 2},
  "components": [
    {"reference": "U1", "library": "Package_QFP", "footprint": "LQFP-48_7x7mm_P0.5mm",
     "value": "STM32F103C8T6", "x": 25, "y": 25, "side": "F", "rotation": 0}
  ],
  "connections": [
    {"from": "U1", "from_pad": "12", "to": "J2", "to_pad": "1", "net": "USART1_TX"}
  ],
  "zones": [
    {"net": "GND", "layer": "B.Cu", "x": 0, "y": 0, "width": 50, "height": 50}
  ],
  "net_classes": [
    {"name": "Power", "track_width": 0.4, "clearance": 0.3}
  ]
}
```

## 使用方法

### 通过 MCP 工具（推荐，需重启 Hermes 后可用）

```
kicad_generate_from_template {template: "stm32f103_minimal"}
```

### 通过脚本测试

```bash
"D:/sofeware/EDA/bin/python.exe" "D:/Hermes/kicad-mcp-bridge/test_template.py"
```

## 已有模板

| 模板 | 文件 | 元件数 | 连接数 |
|------|------|--------|--------|
| STM32F103C8T6 最小系统 | `stm32f103_minimal.json` | 20 | 25 |
| ESP32-WROOM-32 最小系统 | `esp32_minimal.json` | 24 | 22 |
| Arduino Nano 兼容板 | `arduino_nano.json` | 22 | 19 |
| USB 转串口 CH340G | `usb_uart_ch340g.json` | 12 | 18 |

## 新增模板步骤

1. 创建 `templates/<name>.json`
2. **封装名先验证**：`ls "D:/sofeware/EDA/share/kicad/footprints/<库名>.pretty/" | grep <关键词>` — KiCad 用横杠不是下划线
3. 焊盘编号从 `kicad_find_footprint_pads` 获取
4. 测试：`kicad_generate_from_template {template: "<name>"}`
5. 确认无 warnings 且所有元件放置成功

## 关键 pitfalls

- **封装名用横杠非下划线**：KiCad 10 的 `.pretty` 文件名用 `-` 分隔，如 `USB_Micro-B_Molex-105017-0001`。先用 `ls` 确认再写模板
- **连接依赖焊盘编号**：from_pad/to_pad 错误导致布线跳过（不报错，只有 warning）
- **新工具需重启 Hermes**：MCP 工具列表在会话启动时缓存

## 相关技能

- `pcb-industrial-ai` — IPC-2221 线宽/DFM/硬门控 + 封装命名参考
- `industrial-ai-siemens-mcp` — 三层桥接模式（同架构）
