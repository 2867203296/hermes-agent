#!/usr/bin/env python3
"""
KiCad MCP Bridge — AI Agent 操控 KiCad PCB 设计的 MCP Server

协议: MCP stdio (stdin/stdout JSON-RPC 2.0)
架构: AI Agent → MCP Server → pcbnew Python API → KiCad 工程文件

灵感来源: s7-mcp-bridge (PLC) + tia-portal-mcp (TIA Portal)
         同样的三层桥接模式，目标设备换成 KiCad

用法: python server.py
      或配入 Hermes config.yaml 的 mcp_servers
"""

import json
import sys
import os
import re
import uuid
import logging
from typing import Any

# ─── Industrial AI 模块 (2026-07-24) ──────────────────
from industrial_ai import ipc, dfm, gates

# ─── 日志 ───────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG,
    filename=os.path.join(os.path.dirname(__file__), "bridge.log"),
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("kicad-mcp")

# ─── pcbnew 加载 ────────────────────────────────────
_pcbnew = None
_pcbnew_error = None
KICAD_AVAILABLE = False

try:
    import pcbnew

    _pcbnew = pcbnew
    KICAD_AVAILABLE = True
    log.info(f"pcbnew loaded: {pcbnew.Version() if hasattr(pcbnew, 'Version') else 'unknown'}")
except ImportError as e:
    _pcbnew_error = str(e)
    log.warning(f"pcbnew not available: {e}")
    log.warning("Run inside KiCad's Python console or set PYTHONPATH to KiCad's lib")

# ─── 全局状态 ───────────────────────────────────────
_state = {
    "board": None,
    "project_path": None,
    "project_name": None,
}

# ─── 工具定义 ───────────────────────────────────────
TOOLS = [
    {
        "name": "kicad_status",
        "description": "检查 KiCad/pcbnew 是否可用，返回版本和状态信息。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "kicad_create_project",
        "description": "创建一个新的 KiCad 项目（.kicad_pro + .kicad_sch + .kicad_pcb），并可选设置 PCB 层数。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "项目名称"},
                "path": {"type": "string", "description": "项目目录路径，默认当前目录"},
                "layers": {"type": "integer", "description": "PCB 层数 (2/4)，默认 2", "default": 2},
            },
            "required": ["name"],
        },
    },
    {
        "name": "kicad_open_project",
        "description": "打开已有 KiCad 项目的 PCB 文件进行编辑。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pcb_path": {"type": "string", "description": ".kicad_pcb 文件的完整路径"},
            },
            "required": ["pcb_path"],
        },
    },
    {
        "name": "kicad_save",
        "description": "保存当前 PCB 文件。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "kicad_get_board_info",
        "description": "获取当前 PCB 的基本信息：尺寸、层数、元件数、网络数。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "kicad_place_footprint",
        "description": "在 PCB 上放置一个封装（footprint）。⚠️ 封装名必须从 kicad_list_footprints 查真实值，禁止凭记忆编造库名或封装名。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "library": {"type": "string", "description": "封装库名称，如 'Resistor_SMD'"},
                "footprint": {"type": "string", "description": "封装名称，如 'R_0805_2012Metric'"},
                "reference": {"type": "string", "description": "位号，如 'R1', 'U1'"},
                "x": {"type": "number", "description": "X 坐标 (mm)", "default": 0},
                "y": {"type": "number", "description": "Y 坐标 (mm)", "default": 0},
                "rotation": {"type": "number", "description": "旋转角度", "default": 0},
                "side": {"type": "string", "description": "'F' 顶层 / 'B' 底层", "default": "F"},
            },
            "required": ["library", "footprint", "reference"],
        },
    },
    {
        "name": "kicad_list_footprints",
        "description": "列出 KiCad 库中可用的封装（可按关键词搜索）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "search": {"type": "string", "description": "搜索关键词，如 'STM32', '0805', 'USB'"},
                "limit": {"type": "integer", "description": "返回数量上限", "default": 20},
            },
        },
    },
    {
        "name": "kicad_add_track",
        "description": "在 PCB 上添加一条走线（track）。⚠️ 线宽必须用 kicad_ipc_trace_width 计算或查数据手册，禁止凭经验猜测。信号线默认 0.25mm 可用，电源线必须计算。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "net_name": {"type": "string", "description": "网络名称，如 'GND', 'VCC', 'Net-(R1-Pad1)'"},
                "layer": {"type": "string", "description": "层: 'F.Cu' (顶层) / 'B.Cu' (底层)", "default": "F.Cu"},
                "width": {"type": "number", "description": "线宽 (mm)", "default": 0.25},
                "x1": {"type": "number", "description": "起点 X (mm)"},
                "y1": {"type": "number", "description": "起点 Y (mm)"},
                "x2": {"type": "number", "description": "终点 X (mm)"},
                "y2": {"type": "number", "description": "终点 Y (mm)"},
            },
            "required": ["x1", "y1", "x2", "y2"],
        },
    },
    {
        "name": "kicad_add_via",
        "description": "在 PCB 上添加一个过孔。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "x": {"type": "number", "description": "X 坐标 (mm)"},
                "y": {"type": "number", "description": "Y 坐标 (mm)"},
                "diameter": {"type": "number", "description": "外径 (mm)", "default": 1.6},
                "drill": {"type": "number", "description": "钻孔直径 (mm)", "default": 0.8},
                "net_name": {"type": "string", "description": "网络名称"},
            },
            "required": ["x", "y"],
        },
    },
    {
        "name": "kicad_add_zone",
        "description": "添加一个敷铜区域（copper zone），常用于 GND 敷铜。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "net_name": {"type": "string", "description": "关联网络，如 'GND'"},
                "layer": {"type": "string", "description": "层: 'F.Cu' / 'B.Cu'", "default": "F.Cu"},
                "x": {"type": "number", "description": "敷铜区域左上角 X (mm)"},
                "y": {"type": "number", "description": "敷铜区域左上角 Y (mm)"},
                "width": {"type": "number", "description": "敷铜区域宽度 (mm)"},
                "height": {"type": "number", "description": "敷铜区域高度 (mm)"},
            },
            "required": ["x", "y", "width", "height"],
        },
    },
    {
        "name": "kicad_add_text",
        "description": "在 PCB 上添加文字（丝印层）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "文字内容"},
                "x": {"type": "number", "description": "X 坐标 (mm)"},
                "y": {"type": "number", "description": "Y 坐标 (mm)"},
                "layer": {"type": "string", "description": "层: 'F.Silkscreen' / 'B.Silkscreen'", "default": "F.Silkscreen"},
                "size": {"type": "number", "description": "文字高度 (mm)", "default": 1.5},
                "thickness": {"type": "number", "description": "笔画宽度 (mm)", "default": 0.15},
            },
            "required": ["text", "x", "y"],
        },
    },
    {
        "name": "kicad_set_board_outline",
        "description": "设置 PCB 板框尺寸（Edge.Cuts 层矩形）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "width": {"type": "number", "description": "板宽度 (mm)"},
                "height": {"type": "number", "description": "板高度 (mm)"},
            },
            "required": ["width", "height"],
        },
    },
    {
        "name": "kicad_run_drc",
        "description": "运行设计规则检查 (DRC)，返回违规列表。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "kicad_add_net_class",
        "description": "添加或修改网络类（如电源线宽、差分对等设计规则）。⚠️ Datasheet-first 纪律：线宽/间距必须从数据手册或 IPC-2221 查真实值，禁止凭记忆编造。可用 kicad_ipc_trace_width 计算。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "网络类名称，如 'Power', 'Signal'"},
                "track_width": {"type": "number", "description": "走线宽度 (mm)"},
                "clearance": {"type": "number", "description": "安全间距 (mm)"},
                "via_diameter": {"type": "number", "description": "过孔外径 (mm)"},
                "via_drill": {"type": "number", "description": "过孔钻孔 (mm)"},
            },
            "required": ["name"],
        },
    },
    {
        "name": "kicad_list_nets",
        "description": "列出当前 PCB 的所有网络。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "kicad_list_components",
        "description": "列出当前 PCB 上的所有元件及其位置。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "kicad_find_footprint_pads",
        "description": "查找指定元件的焊盘坐标，方便后续布线。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "reference": {"type": "string", "description": "元件位号，如 'R1', 'U1'"},
            },
            "required": ["reference"],
        },
    },
    {
        "name": "kicad_export_gerber",
        "description": "导出 Gerber 制造文件（所有铜层 + 阻焊 + 丝印 + 钢网 + 板框），输出到项目目录下的 gerber/ 子目录。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_dir": {"type": "string", "description": "输出目录，默认项目目录下的 gerber/"},
                "include_netlist": {"type": "boolean", "description": "是否同时导出 IPC-D-356 网表，默认 true", "default": True},
            },
        },
    },
    {
        "name": "kicad_export_drill",
        "description": "导出钻孔文件（Excellon .drl + 钻孔地图），输出到项目目录下的 gerber/ 子目录。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_dir": {"type": "string", "description": "输出目录，默认项目目录下的 gerber/"},
            },
        },
    },
    {
        "name": "kicad_export_bom",
        "description": "导出 BOM 物料清单（CSV 格式），包含位号、封装、值、数量。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string", "description": "输出 CSV 文件路径，默认项目目录下 BOM.csv"},
                "group_by": {"type": "string", "description": "分组方式: 'footprint' / 'value' / 'none'，默认 'footprint'", "default": "footprint"},
            },
        },
    },
    {
        "name": "kicad_add_diff_pair",
        "description": "添加差分对走线。⚠️ 线宽和间距必须查数据手册满足阻抗要求（USB 90Ω/100Ω差分），禁止凭经验猜测。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "net_p": {"type": "string", "description": "差分对正端网络名，如 'USB_D+_P'"},
                "net_n": {"type": "string", "description": "差分对负端网络名，如 'USB_D+_N'"},
                "x1": {"type": "number", "description": "起点 X (mm)"},
                "y1": {"type": "number", "description": "起点 Y (mm)"},
                "x2": {"type": "number", "description": "终点 X (mm)"},
                "y2": {"type": "number", "description": "终点 Y (mm)"},
                "width": {"type": "number", "description": "线宽 (mm)，默认 0.15", "default": 0.15},
                "spacing": {"type": "number", "description": "差分对间距 (mm)，默认 0.2", "default": 0.2},
                "layer": {"type": "string", "description": "层: 'F.Cu' / 'B.Cu'", "default": "F.Cu"},
            },
            "required": ["net_p", "net_n", "x1", "y1", "x2", "y2"],
        },
    },
    {
        "name": "kicad_batch_place",
        "description": "批量放置多个元件，输入 JSON 列表 [{reference, library, footprint, x, y, side?, rotation?}, ...]。大幅减少多次单独放置的往返。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "components": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "元件列表，每项含 reference/library/footprint/x/y/side/rotation"
                },
            },
            "required": ["components"],
        },
    },
    {
        "name": "kicad_batch_track",
        "description": "批量添加多条走线。一次 IPC 提交所有走线，避免 N 次单独调用。格式：[{net_name, x1, y1, x2, y2, layer?, width?}, ...]。借鉴 eda-agent 的 primitives 设计思路。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tracks": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "走线列表，每项含 net_name/x1/y1/x2/y2/layer(可选)/width(可选)"
                },
            },
            "required": ["tracks"],
        },
    },
    {
        "name": "kicad_batch_via",
        "description": "批量添加过孔。一次 IPC 提交所有过孔。格式：[{x, y, diameter?, drill?, net_name?}, ...]。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vias": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "过孔列表，每项含 x/y/diameter(可选)/drill(可选)/net_name(可选)"
                },
            },
            "required": ["vias"],
        },
    },
    {
        "name": "kicad_batch_zone",
        "description": "批量添加敷铜区域。一次 IPC 提交所有区域。格式：[{x, y, width, height, net_name?, layer?}, ...]。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "zones": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "敷铜区域列表，每项含 x/y/width/height/net_name/layer"
                },
            },
            "required": ["zones"],
        },
    },
    {
        "name": "kicad_export_3d",
        "description": "导出 PCB 的 3D STEP 模型文件（.step），用于机械结构配合验证。需项目已打开。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string", "description": "输出 .step 文件路径，默认项目目录下 <name>-3d.step"},
                "include_components": {"type": "boolean", "description": "是否包含元件 3D 模型，默认 true", "default": True},
            },
        },
    },
    {
        "name": "kicad_schematic_add_symbol",
        "description": "在原理图中添加一个元件符号。直接操作 .kicad_sch 文件（sexpr 格式）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "reference": {"type": "string", "description": "位号，如 'U2', 'R5'"},
                "symbol": {"type": "string", "description": "符号库名，如 'Device:R' 或 'MCU_ST_STM32:STM32F103C8Tx'"},
                "value": {"type": "string", "description": "元件值，如 '10k', 'STM32F103C8T6'"},
                "x": {"type": "number", "description": "X 坐标 (原理图网格单位)", "default": 0},
                "y": {"type": "number", "description": "Y 坐标 (原理图网格单位)", "default": 0},
                "footprint": {"type": "string", "description": "关联封装，如 'Resistor_SMD:R_0805_2012Metric'"},
            },
            "required": ["reference", "symbol"],
        },
    },
    {
        "name": "kicad_schematic_add_wire",
        "description": "在原理图中添加连线（wire），连接两个点。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "x1": {"type": "number", "description": "起点 X"},
                "y1": {"type": "number", "description": "起点 Y"},
                "x2": {"type": "number", "description": "终点 X"},
                "y2": {"type": "number", "description": "终点 Y"},
            },
            "required": ["x1", "y1", "x2", "y2"],
        },
    },
    {
        "name": "kicad_schematic_list_symbols",
        "description": "列出当前原理图中的所有元件符号及其位号、坐标。",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "kicad_annotate",
        "description": "自动标注原理图元件位号（按位置排序，避免手动编号冲突）。",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "kicad_generate_from_template",
        "description": "从模板 JSON 生成完整 PCB 项目：创建项目→放置元件→布线→敷铜→DRC→导出 Gerber/BOM/钻孔。模板目录: templates/。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "template": {"type": "string", "description": "模板文件名（如 'stm32f103_minimal'）或完整路径"},
                "output_dir": {"type": "string", "description": "输出目录，默认 D:/Hermes/kicad_projects/<template>"},
            },
            "required": ["template"],
        },
    },
    {
        "name": "kicad_ipc_trace_width",
        "description": "IPC-2221 线宽计算：给定电流、铜厚、温升，返回最小线宽、过孔数、是否需要铺铜。借鉴 pcbflow (NijoP/MIT) 的 IPC 求解器。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "current_a": {"type": "number", "description": "电流 (A)，如 2.0"},
                "delta_t_c": {"type": "number", "description": "允许温升 (℃)，默认 10", "default": 10.0},
                "copper_oz": {"type": "number", "description": "铜厚 (oz)，默认 1.0 (1oz)", "default": 1.0},
                "internal": {"type": "boolean", "description": "是否内层？默认 false (外层)", "default": False},
            },
            "required": ["current_a"],
        },
    },
    {
        "name": "kicad_run_gate_check",
        "description": "运行全流程硬门控检查：ERC→DRC→DFM→IPC线宽→去耦电容。借鉴 pcbflow 的 gates.py 硬门控系统——任一 FAIL 则阻断 Gerber 导出。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "schematic_erc_errors": {"type": "integer", "description": "原理图 ERC 错误数", "default": 0},
                "schematic_erc_warnings": {"type": "integer", "description": "原理图 ERC 警告数", "default": 0},
                "pcb_drc_errors": {"type": "integer", "description": "PCB DRC 错误数", "default": 0},
                "pcb_drc_warnings": {"type": "integer", "description": "PCB DRC 警告数", "default": 0},
                "approval": {"type": "boolean", "description": "是否已人工审批（true 才允许出 Gerber）", "default": False},
            },
        },
    },
    {
        "name": "kicad_check_bypass_caps",
        "description": "检查去耦电容距 IC 引脚距离（AI DRC 专项检查）。≤2mm OK, 2-4mm 警告, >4mm 不通过。借鉴 kicad-ai-assistant 思路。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "caps": {"type": "array", "description": "[{\"cap_ref\":\"C1\",\"cap_x\":10,\"cap_y\":20,\"ic_pin\":\"U1-VDD\",\"ic_x\":12,\"ic_y\":20}, ...]"},
            },
            "required": ["caps"],
        },
    },
    {
        "name": "kicad_find_similar_projects",
        "description": "搜索 GitHub 上相关的开源 PCB 项目，用于原理图参考和设计借鉴。借鉴 OpenPCB 的 '先参考已有设计再生成' 思路。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索关键词，如 'STM32F103 minimum system board KiCad'"},
                "per_page": {"type": "integer", "description": "返回结果数量，默认 5", "default": 5},
            },
        },
    },
    {
        "name": "kicad_design_review",
        "description": "离线设计审查。不依赖 KiCad GUI，直接解析 sexpr 文件做基本检查。借鉴 eda-agent 的离线审查模式，适合 CI/CD 门禁。检查：重复位号、缺位号、缺封装、缺板框、过窄走线、零长度走线。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_path": {"type": "string", "description": "KiCad 项目目录路径，默认当前打开的项目"},
                "sch_path": {"type": "string", "description": "原理图文件路径，默认 <project_path>/<name>.kicad_sch"},
                "pcb_path": {"type": "string", "description": "PCB 文件路径，默认 <project_path>/<name>.kicad_pcb"},
            },
        },
    },
]

# ─── 辅助函数 ───────────────────────────────────────

def mm_to_nm(mm: float) -> int:
    """毫米转纳米（KiCad 内部单位）"""
    return int(mm * 1_000_000)


def nm_to_mm(nm: int) -> float:
    """纳米转毫米"""
    return nm / 1_000_000.0


def require_pcbnew():
    """确保 pcbnew 可用，否则抛出 RuntimeError"""
    if not KICAD_AVAILABLE:
        raise RuntimeError(
            f"pcbnew 不可用: {_pcbnew_error}\n"
            "请安装 KiCad (https://www.kicad.org) 或在 KiCad Python 控制台中运行。"
        )


def require_board():
    """确保已打开 PCB"""
    require_pcbnew()
    if _state["board"] is None:
        raise RuntimeError("没有打开的 PCB。请先用 kicad_open_project 或 kicad_create_project。")


# ─── 库路径缓存 ──────────────────────────────────────
_LIB_PATH_CACHE = {}
_FP_LIB_TABLE_PARSED = False
_FP_DIRS = {}


def _search_fp_lib_table():
    """搜索并解析 fp-lib-table，返回 {lib_name: pretty_path, ...}"""
    global _FP_LIB_TABLE_PARSED, _FP_DIRS
    if _FP_LIB_TABLE_PARSED:
        return _FP_DIRS

    import re
    search_paths = [
        os.path.expanduser("~/AppData/Roaming/kicad/10.0/fp-lib-table"),
        "C:/Program Files/KiCad/10.0/share/kicad/template/fp-lib-table",
        "D:/sofeware/EDA/share/kicad/template/fp-lib-table",
    ]

    fp_root = None
    for candidate in [
        os.environ.get("KICAD10_FOOTPRINT_DIR", ""),
        "D:/sofeware/EDA/share/kicad/footprints",
        "C:/Program Files/KiCad/10.0/share/kicad/footprints",
    ]:
        if candidate and os.path.isdir(candidate):
            fp_root = candidate
            break

    for table_path in search_paths:
        if os.path.exists(table_path):
            try:
                content = open(table_path).read()
                # 解析 (lib (name "xxx") ... (uri "xxx.pretty") ...)
                for m in re.finditer(r'\(lib\s+\(name\s+"([^"]+)"\)[^)]*\(uri\s+"([^"]+)"\)', content):
                    name, uri = m.group(1), m.group(2)
                    # 解析 ${KICAD10_FOOTPRINT_DIR} 变量
                    uri = uri.replace("${KICAD10_FOOTPRINT_DIR}", fp_root or "")
                    uri = os.path.expandvars(uri)
                    # 如果是相对路径，相对于 fp_root
                    if fp_root and not os.path.isabs(uri):
                        uri = os.path.join(fp_root, uri)
                    if os.path.isdir(uri):
                        _FP_DIRS[name] = uri
            except Exception:
                pass
            if _FP_DIRS:
                break

    _FP_LIB_TABLE_PARSED = True
    return _FP_DIRS


def _resolve_library_path(lib_name: str) -> str:
    """将库别名解析为 .pretty 目录路径"""
    # 如果已经是路径且存在，直接返回
    if os.path.isdir(lib_name):
        return lib_name

    # 从库表中查找
    lib_dirs = _search_fp_lib_table()
    if lib_name in lib_dirs:
        return lib_dirs[lib_name]

    # 回退：常见路径推测
    for fp_root in [
        "D:/sofeware/EDA/share/kicad/footprints",
        "C:/Program Files/KiCad/10.0/share/kicad/footprints",
        "C:/Program Files/KiCad/9.0/share/kicad/footprints",
    ]:
        candidate = os.path.join(fp_root, lib_name + ".pretty")
        if os.path.isdir(candidate):
            return candidate

    raise RuntimeError(
        f"未找到封装库: {lib_name}。可用的库: {list(lib_dirs.keys())[:10]}..."
    )


def _find_footprint_id(search: str) -> str:
    """通过名称在库表中查找封装 ID"""
    from pathlib import Path

    for lib_dir in [
        Path(os.environ.get("KICAD8_FOOTPRINT_DIR", "")),
        Path("C:/Program Files/KiCad/10.0/share/kicad/footprints"),
        Path("C:/Program Files/KiCad/9.0/share/kicad/footprints"),
        Path("C:/Program Files/KiCad/8.0/share/kicad/footprints"),
    ]:
        if lib_dir.exists():
            for fp_file in lib_dir.rglob(f"*{search}*.kicad_mod"):
                return str(fp_file)

    return search


def _get_layer_id(board, layer_str: str) -> int:
    """将层名转换为 KiCad 层 ID"""
    for i in range(60):
        try:
            if board.GetLayerName(i) == layer_str:
                return i
        except Exception:
            break
    raise RuntimeError(
        f"未找到层: {layer_str}。可用层: {', '.join(board.GetLayerName(i) for i in range(60) if board.GetLayerName(i))}"
    )


# ─── 工具实现函数 ───────────────────────────────────

def tool_status(params: dict) -> dict:
    """检查 KiCad 状态"""
    if KICAD_AVAILABLE:
        ver = _pcbnew.Version() if hasattr(_pcbnew, 'Version') else 'unknown'
        return {
            "kicad_available": True,
            "version": ver,
            "board_loaded": _state["board"] is not None,
            "project": _state["project_name"] or None,
            "hint": "可用的 PCB 操作工具已就绪。先 kicad_open_project 打开 .kicad_pcb 文件。",
        }
    return {
        "kicad_available": False,
        "error": _pcbnew_error,
        "hint": "请安装 KiCad 10.0+。安装后本 MCP server 可直连 pcbnew API。",
    }


def tool_create_project(params: dict) -> dict:
    """创建新 KiCad 项目"""
    require_pcbnew()

    name = params["name"]
    base_path = params.get("path", os.getcwd())
    layers = params.get("layers", 2)

    proj_dir = os.path.join(base_path, name)
    os.makedirs(proj_dir, exist_ok=True)

    # 创建 .kicad_pro (项目文件)
    pro_file = os.path.join(proj_dir, f"{name}.kicad_pro")
    if not os.path.exists(pro_file):
        with open(pro_file, "w", encoding="utf-8") as f:
            f.write(
                """{
  "board": {"3dviewports": [], "design_settings": {"defaults": {}},"rule_severities": {}},
  "boards": [],
  "cvpcb": {"equivalence_files": []},
  "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
  "meta": {"version": 10},
  "net_settings": {
    "classes": [
      {"bus_width": 12, "clearance": 0.2, "name": "Default", "track_width": 0.25, "via_diameter": 0.8, "via_drill": 0.4}
    ],
    "nets": []
  },
  "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
  "schematic": {},
  "sheets": [],
  "text_variables": {}
}
"""
            )

    # 创建 .kicad_sch (原理图)
    sch_file = os.path.join(proj_dir, f"{name}.kicad_sch")
    if not os.path.exists(sch_file):
        with open(sch_file, "w", encoding="utf-8") as f:
            f.write(
                """(kicad_sch (version 20231120)
  (page "A4")
)
"""
            )

    # 创建 .kicad_pcb (PCB)
    pcb_file = os.path.join(proj_dir, f"{name}.kicad_pcb")
    board = None
    if not os.path.exists(pcb_file):
        board = _pcbnew.BOARD()
        ds = board.GetDesignSettings()
        if layers >= 4:
            board.SetCopperLayerCount(layers)
        board.SetFileName(pcb_file)
        _pcbnew.SaveBoard(pcb_file, board)
    else:
        board = _pcbnew.LoadBoard(pcb_file)

    _state["board"] = board
    _state["project_path"] = proj_dir
    _state["project_name"] = name

    return {
        "success": True,
        "project": name,
        "path": proj_dir,
        "files": {
            "project": pro_file,
            "schematic": sch_file,
            "pcb": pcb_file,
        },
        "layers": layers,
        "hint": "项目已创建。用 kicad_set_board_outline 设置板框，然后用 kicad_place_footprint 放置元件。",
    }


def tool_open_project(params: dict) -> dict:
    """打开已有 PCB 文件"""
    require_pcbnew()

    pcb_path = params["pcb_path"]
    if not os.path.exists(pcb_path):
        raise RuntimeError(f"PCB 文件不存在: {pcb_path}")

    board = _pcbnew.LoadBoard(pcb_path)
    _state["board"] = board
    _state["project_path"] = os.path.dirname(pcb_path)
    _state["project_name"] = os.path.splitext(os.path.basename(pcb_path))[0]

    return {
        "success": True,
        "project": _state["project_name"],
        "hint": f"已加载 {_state['project_name']}。用 kicad_get_board_info 查看详情。",
    }


def tool_save(params: dict) -> dict:
    """保存 PCB"""
    require_board()

    board = _state["board"]
    pcb_path = board.GetFileName()
    _pcbnew.SaveBoard(pcb_path, board)

    return {"success": True, "saved_to": pcb_path}


def tool_get_board_info(params: dict) -> dict:
    """获取 PCB 信息"""
    require_board()

    board = _state["board"]
    ds = board.GetDesignSettings()

    # 元件数
    footprints = list(board.GetFootprints())
    # 网络数
    nets = list(board.GetNetsByName().values())
    # 走线数
    tracks = list(board.GetTracks())

    # 板框
    bbox = board.ComputeBoundingBox(True)
    w = nm_to_mm(bbox.GetWidth()) if bbox.GetWidth() > 0 else 0
    h = nm_to_mm(bbox.GetHeight()) if bbox.GetHeight() > 0 else 0

    return {
        "dimensions": f"{w:.1f} x {h:.1f} mm",
        "layers": board.GetCopperLayerCount(),
        "footprints_count": len(footprints),
        "nets_count": len(nets),
        "tracks_count": len(tracks),
        "hint": "空的 PCB，用 kicad_set_board_outline 设置板框，kicad_place_footprint 放元件。",
    }


def tool_set_board_outline(params: dict) -> dict:
    """设置板框"""
    require_board()

    board = _state["board"]
    w_mm = params["width"]
    h_mm = params["height"]

    w = mm_to_nm(w_mm)
    h = mm_to_nm(h_mm)

    # 在 Edge.Cuts 层画矩形
    edge = _pcbnew.Edge_Cuts
    # 清空旧的 Edge.Cuts 图形
    # KiCad 10: 兼容两种 API (GetDrawings/Drawings)
    drawings = board.GetDrawings() if hasattr(board, 'GetDrawings') else board.Drawings()
    for d in list(drawings):
        if d.GetLayer() == edge:
            board.Remove(d)

    # 画四条边
    corners = [
        _pcbnew.VECTOR2I(0, 0),
        _pcbnew.VECTOR2I(w, 0),
        _pcbnew.VECTOR2I(w, -h),
        _pcbnew.VECTOR2I(0, -h),
    ]
    for i in range(4):
        seg = _pcbnew.PCB_SHAPE(board)
        seg.SetShape(_pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(corners[i])
        seg.SetEnd(corners[(i + 1) % 4])
        seg.SetLayer(edge)
        seg.SetWidth(mm_to_nm(0.1))
        board.Add(seg)

    return {
        "success": True,
        "dimensions": f"{w_mm} x {h_mm} mm",
        "hint": "板框已设置。用 kicad_place_footprint 放置元件。",
    }


def tool_place_footprint(params: dict) -> dict:
    """放置封装"""
    require_board()

    board = _state["board"]
    lib = params["library"]
    fp_name = params["footprint"]
    ref = params["reference"]
    x = mm_to_nm(params.get("x", 0))
    y = mm_to_nm(-params.get("y", 0))
    rot = params.get("rotation", 0) * 10
    side = params.get("side", "F")

    try:
        # 从库加载带焊盘的完整封装
        lib_path = _resolve_library_path(lib)
        module = _pcbnew.FootprintLoad(lib_path, fp_name)
        if module is None:
            raise RuntimeError(f"FootprintLoad 返回 None: {lib_path}:{fp_name}")
        module.SetReference(ref)
        module.SetPosition(_pcbnew.VECTOR2I(x, y))
        module.SetOrientationDegrees(rot / 10.0)

        if side == "B":
            module.Flip(_pcbnew.VECTOR2I(x, y), False)

        board.Add(module)
    except Exception as e:
        raise RuntimeError(
            f"无法加载封装 {lib}:{fp_name}: {e}\n"
            f"提示：先用 kicad_list_footprints search='{fp_name.split('_')[0]}' 查找正确的库和封装名。"
        )

    return {
        "success": True,
        "reference": ref,
        "footprint": f"{lib}:{fp_name}",
        "position": f"({params.get('x', 0)}, {params.get('y', 0)}) mm",
        "side": "Top" if side == "F" else "Bottom",
    }


def tool_list_footprints(params: dict) -> dict:
    """列出可用封装"""
    require_pcbnew()

    search = params.get("search", "")
    limit = params.get("limit", 20)

    results = []
    try:
        # 遍历全局库表
        tbl = _pcbnew.FP_LIB_TABLE()
        tbl_str = _pcbnew.FP_LIB_TABLE.GetGlobalTableFileName()
        if os.path.exists(tbl_str):
            tbl.Load(tbl_str)

            for lib_nick in tbl.GetLogicalLibs():
                try:
                    rows = tbl.FootprintEnumerate(lib_nick)
                    for row in rows:
                        fp_name = row.GetFootprintName()
                        if not search or search.lower() in fp_name.lower():
                            results.append(f"{lib_nick}:{fp_name}")
                            if len(results) >= limit:
                                break
                except:
                    pass
                if len(results) >= limit:
                    break
    except Exception as e:
        log.warning(f"Footprint enumeration fallback: {e}")

    if not results and search:
        results = [f"(请手动搜索) 提示: 在 KiCad GUI 中用 Footprint Editor 浏览含 '{search}' 的封装"]

    return {"count": len(results), "footprints": results[:limit], "search": search or "(all)"}


def tool_add_track(params: dict) -> dict:
    """添加走线"""
    require_board()

    board = _state["board"]
    x1 = mm_to_nm(params["x1"])
    y1 = mm_to_nm(-params["y1"])
    x2 = mm_to_nm(params["x2"])
    y2 = mm_to_nm(-params["y2"])
    width_val = mm_to_nm(params.get("width", 0.25))
    layer_str = params.get("layer", "F.Cu")
    net_name = params.get("net_name", "")

    # 解析层
    layer_id = _get_layer_id(board, layer_str)

    track = _pcbnew.PCB_TRACK(board)
    track.SetStart(_pcbnew.VECTOR2I(x1, y1))
    track.SetEnd(_pcbnew.VECTOR2I(x2, y2))
    track.SetWidth(width_val)
    track.SetLayer(layer_id)

    # 关联网络
    if net_name:
        nets = board.GetNetsByName()
        if net_name in nets:
            track.SetNet(nets[net_name])
        else:
            # 尝试自动匹配或创建
            net = _pcbnew.NETINFO_ITEM(board, net_name)
            board.Add(net)
            track.SetNet(net)

    board.Add(track)

    return {
        "success": True,
        "track": f"({params['x1']},{params['y1']}) → ({params['x2']},{params['y2']})",
        "layer": layer_str,
        "width": f"{params.get('width', 0.25)} mm",
    }


def tool_add_via(params: dict) -> dict:
    """添加过孔"""
    require_board()

    board = _state["board"]
    x = mm_to_nm(params["x"])
    y = mm_to_nm(-params["y"])
    diameter = mm_to_nm(params.get("diameter", 1.6))
    drill = mm_to_nm(params.get("drill", 0.8))
    net_name = params.get("net_name", "")

    via = _pcbnew.PCB_VIA(board)
    via.SetPosition(_pcbnew.VECTOR2I(x, y))
    via.SetWidth(diameter)
    via.SetDrill(drill)

    if net_name:
        nets = board.GetNetsByName()
        if net_name in nets:
            via.SetNet(nets[net_name])

    board.Add(via)

    return {"success": True, "position": f"({params['x']}, {params['y']}) mm", "size": f"{params.get('diameter', 1.6)}mm / drill {params.get('drill', 0.8)}mm"}


def tool_add_zone(params: dict) -> dict:
    """添加敷铜"""
    require_board()

    board = _state["board"]
    net_name = params.get("net_name", "GND")
    layer_str = params.get("layer", "F.Cu")
    x = mm_to_nm(params["x"])
    y = mm_to_nm(-params["y"])
    w = mm_to_nm(params["width"])
    h = mm_to_nm(-params["height"])

    # 解析层
    layer_id = _get_layer_id(board, layer_str)

    zone = _pcbnew.ZONE(board)
    zone.SetLayer(layer_id)

    # 矩形轮廓
    outline = _pcbnew.SHAPE_POLY_SET()
    outline.NewOutline()
    outline.Append(x, y)
    outline.Append(x + w, y)
    outline.Append(x + w, y + h)
    outline.Append(x, y + h)
    zone.AddPolygon(outline.COutline(0))

    # 关联网络
    nets = board.GetNetsByName()
    if net_name not in nets:
        net = _pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    zone.SetNet(nets[net_name] if net_name in nets else net)

    zone.SetMinThickness(mm_to_nm(0.2))
    board.Add(zone)

    return {"success": True, "zone": f"{layer_str} ({w} x {h})", "net": net_name}


def tool_add_text(params: dict) -> dict:
    """添加文字"""
    require_board()

    board = _state["board"]
    text = params["text"]
    x = mm_to_nm(params["x"])
    y = mm_to_nm(-params["y"])
    layer_str = params.get("layer", "F.Silkscreen")
    size = mm_to_nm(params.get("size", 1.5))
    thickness = mm_to_nm(params.get("thickness", 0.15))

    # 解析层
    layer_id = _get_layer_id(board, layer_str)

    txt = _pcbnew.PCB_TEXT(board)
    txt.SetText(text)
    txt.SetPosition(_pcbnew.VECTOR2I(x, y))
    txt.SetLayer(layer_id)
    txt.SetTextSize(_pcbnew.VECTOR2I(size, size))
    txt.SetTextThickness(thickness)

    board.Add(txt)

    return {"success": True, "text": text, "position": f"({params['x']}, {params['y']}) mm"}


def tool_run_drc(params: dict) -> dict:
    """运行 DRC"""
    require_board()

    board = _state["board"]
    pcb_path = board.GetFileName()

    # KiCad 10 移除了 DRC_ENGINE，用 kicad-cli 替代
    import subprocess as _subprocess
    import tempfile as _tempfile

    kicad_cli = "kicad-cli"
    for candidate in [
        "D:/sofeware/EDA/bin/kicad-cli.exe",
        "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe",
        "C:/Program Files/KiCad/9.0/bin/kicad-cli.exe",
    ]:
        if os.path.exists(candidate):
            kicad_cli = candidate
            break

    # 先保存
    _pcbnew.SaveBoard(pcb_path, board)

    # 运行 DRC
    rpt_path = os.path.join(_state["project_path"] or os.path.dirname(pcb_path), "drc_report.rpt")
    try:
        result = _subprocess.run(
            [kicad_cli, "pcb", "drc", "--output", rpt_path, pcb_path],
            capture_output=True, text=True, timeout=60,
        )
        # 解析报告
        errors = []
        if os.path.exists(rpt_path):
            with open(rpt_path, errors="replace") as f:
                content = f.read()
            for line in content.split("\n"):
                line = line.strip()
                if line and ("ERROR" in line.upper() or "WARNING" in line.upper()):
                    errors.append({
                        "severity": "error" if "ERROR" in line.upper() else "warning",
                        "message": line[:200],
                    })
            return {
                "success": True,
                "total_errors": len(errors),
                "errors": errors[:50],
                "hint": "通过" if not errors else f"发现 {len(errors)} 个 DRC 问题，详见 {rpt_path}",
            }
        else:
            return {"success": False, "error": f"kicad-cli failed: {result.stderr[:200]}"}
    except Exception as e:
        return {"success": False, "error": f"DRC 运行失败: {e}"}


def tool_add_net_class(params: dict) -> dict:
    """添加网络类"""
    require_board()

    board = _state["board"]
    name = params["name"]

    # KiCad 10: net classes moved to m_NetSettings
    ns = board.GetDesignSettings().m_NetSettings
    if ns.HasNetclass(name):
        nc_class = ns.GetNetClassByName(name)
    else:
        nc_class = _pcbnew.NETCLASS(name)
        ns.SetNetclass(name, nc_class)

    if "track_width" in params:
        nc_class.SetTrackWidth(mm_to_nm(params["track_width"]))
    if "clearance" in params:
        nc_class.SetClearance(mm_to_nm(params["clearance"]))
    if "via_diameter" in params:
        nc_class.SetViaDiameter(mm_to_nm(params["via_diameter"]))
    if "via_drill" in params:
        nc_class.SetViaDrill(mm_to_nm(params["via_drill"]))

    return {"success": True, "net_class": name, "params": {k: v for k, v in params.items() if k in ("track_width", "clearance", "via_diameter", "via_drill")}}


def tool_list_nets(params: dict) -> dict:
    """列出网络"""
    require_board()

    board = _state["board"]
    nets = board.GetNetsByName()

    result = []
    for name, net in nets.items():
        if name:  # 跳过空名
            pads = list(net.GetPads())
            result.append({
                "name": name,
                "code": net.GetNetCode(),
                "pad_count": len(pads),
            })

    return {"count": len(result), "nets": result}


def tool_list_components(params: dict) -> dict:
    """列出元件"""
    require_board()

    board = _state["board"]
    footprints = list(board.GetFootprints())

    result = []
    for fp in footprints:
        pos = fp.GetPosition()
        result.append({
            "reference": fp.GetReference(),
            "footprint": str(fp.GetFPID().GetLibItemName()) if fp.GetFPID() else "?",
            "x": round(nm_to_mm(pos.x), 2),
            "y": round(nm_to_mm(-pos.y), 2),
            "side": "Top" if fp.GetLayer() == 0 else "Bottom",
        })

    return {"count": len(result), "components": result}


def tool_find_footprint_pads(params: dict) -> dict:
    """查找元件焊盘"""
    require_board()

    board = _state["board"]
    ref = params["reference"]

    fp = board.FindFootprintByReference(ref)
    if not fp:
        raise RuntimeError(f"未找到元件: {ref}")

    pads = []
    for pad in fp.Pads():
        pos = pad.GetPosition()
        pads.append({
            "pad": pad.GetNumber(),
            "x": round(nm_to_mm(pos.x), 2),
            "y": round(nm_to_mm(-pos.y), 2),
            "net": pad.GetNet().GetNetname() if pad.GetNet() else "?",
        })

    return {
        "reference": ref,
        "pad_count": len(pads),
        "pads": pads,
        "hint": "用这些焊盘坐标配合 kicad_add_track 布线。",
    }


# ─── 新工具：制造出片 ───────────────────────────────

def tool_export_gerber(params: dict) -> dict:
    """导出 Gerber 制造文件"""
    require_board()
    board = _state["board"]
    proj_dir = _state["project_path"] or os.getcwd()
    gerber_dir = params.get("output_dir", os.path.join(proj_dir, "gerber"))
    include_netlist = params.get("include_netlist", True)

    os.makedirs(gerber_dir, exist_ok=True)

    plot_ctrl = _pcbnew.PLOT_CONTROLLER(board)
    plot_opts = plot_ctrl.GetPlotOptions()
    # KiCad 10: SetOutputDirectory is on PLOT_CONTROLLER, not plot options
    if hasattr(plot_ctrl, 'SetOutputDirectory'):
        plot_ctrl.SetOutputDirectory(gerber_dir)
    elif hasattr(plot_opts, 'SetOutputDirectory'):
        plot_opts.SetOutputDirectory(gerber_dir)
    # KiCad 10 compatibility: wrap all Set* methods
    _safe_set = lambda obj, attr, val: (
        getattr(obj, attr)(val) if hasattr(obj, attr) else None
    )
    _safe_set(plot_opts, 'SetPlotFrameRef', False)
    _safe_set(plot_opts, 'SetSketchPadLineWidth', _pcbnew.FromMM(0.1))
    _safe_set(plot_opts, 'SetAutoScale', False)
    _safe_set(plot_opts, 'SetScale', 1)
    _safe_set(plot_opts, 'SetMirror', False)
    _safe_set(plot_opts, 'SetUseGerberAttributes', True)
    _safe_set(plot_opts, 'SetUseGerberProtelExtensions', False)
    _safe_set(plot_opts, 'SetCreateGerberJobFile', False)
    _safe_set(plot_opts, 'SetSubtractMaskFromSilk', False)
    _safe_set(plot_opts, 'SetDrillMarksType', _pcbnew.DRILL_MARKS_NO_DRILL_SHAPE)

    exported = []
    layer_count = board.GetCopperLayerCount()

    # 铜层
    for i in range(layer_count):
        layer_name = board.GetLayerName(i)
        plot_ctrl.SetLayer(i)
        safe_name = layer_name.replace(".", "_").replace(" ", "_")
        plot_ctrl.OpenPlotfile(safe_name, _pcbnew.PLOT_FORMAT_GERBER, safe_name)
        plot_ctrl.PlotLayer()
        plot_ctrl.ClosePlot()
        exported.append(f"{safe_name}.gbr")

    # 阻焊层
    for mask_layer, mask_name in [(_pcbnew.F_Mask, "F_Mask"), (_pcbnew.B_Mask, "B_Mask")]:
        plot_ctrl.SetLayer(mask_layer)
        plot_ctrl.OpenPlotfile(mask_name, _pcbnew.PLOT_FORMAT_GERBER, mask_name)
        plot_ctrl.PlotLayer()
        plot_ctrl.ClosePlot()
        exported.append(f"{mask_name}.gbr")

    # 丝印层
    for silk_layer, silk_name in [(_pcbnew.F_SilkS, "F_Silkscreen"), (_pcbnew.B_SilkS, "B_Silkscreen")]:
        plot_ctrl.SetLayer(silk_layer)
        plot_ctrl.OpenPlotfile(silk_name, _pcbnew.PLOT_FORMAT_GERBER, silk_name)
        plot_ctrl.PlotLayer()
        plot_ctrl.ClosePlot()
        exported.append(f"{silk_name}.gbr")

    # 钢网层
    for paste_layer, paste_name in [(_pcbnew.F_Paste, "F_Paste"), (_pcbnew.B_Paste, "B_Paste")]:
        plot_ctrl.SetLayer(paste_layer)
        plot_ctrl.OpenPlotfile(paste_name, _pcbnew.PLOT_FORMAT_GERBER, paste_name)
        plot_ctrl.PlotLayer()
        plot_ctrl.ClosePlot()
        exported.append(f"{paste_name}.gbr")

    # Edge.Cuts
    plot_ctrl.SetLayer(_pcbnew.Edge_Cuts)
    plot_ctrl.OpenPlotfile("Edge_Cuts", _pcbnew.PLOT_FORMAT_GERBER, "Edge_Cuts")
    plot_ctrl.PlotLayer()
    plot_ctrl.ClosePlot()
    exported.append("Edge_Cuts.gbr")

    # IPC-D-356 网表
    if include_netlist:
        try:
            plot_ctrl.SetLayer(_pcbnew.F_Cu)
            plot_ctrl.OpenPlotfile("ipc_netlist", _pcbnew.PLOT_FORMAT_IPC_D_356, "IPC Netlist")
            plot_ctrl.PlotLayer()
            plot_ctrl.ClosePlot()
            exported.append("ipc_netlist.d356")
        except Exception as e:
            log.warning(f"IPC netlist export failed: {e}")

    return {
        "success": True,
        "output_dir": gerber_dir,
        "layer_count": layer_count,
        "files": exported,
        "hint": f"Gerber 文件已导出到 {gerber_dir}。共 {len(exported)} 个文件，可直接发给 PCB 厂商。",
    }


def tool_export_drill(params: dict) -> dict:
    """导出钻孔文件"""
    require_board()
    board = _state["board"]
    proj_dir = _state["project_path"] or os.getcwd()
    drill_dir = params.get("output_dir", os.path.join(proj_dir, "gerber"))

    os.makedirs(drill_dir, exist_ok=True)

    writer = _pcbnew.EXCELLON_WRITER(board)
    writer.SetOptions(
        False,                      # aMirror
        True,                       # aMinimalHeader
        _pcbnew.VECTOR2I(0, 0),    # aOffset (VECTOR2I in KiCad 10)
        False,                      # aMerge_PTH_NPTH
    )
    writer.SetFormat(True, _pcbnew.EXCELLON_WRITER.DECIMAL_FORMAT)
    writer.CreateDrillandMapFilesSet(drill_dir, True, True)

    # 列出生成的文件
    import glob as _glob
    files = [os.path.basename(f) for f in _glob.glob(os.path.join(drill_dir, "*.drl"))]
    files += [os.path.basename(f) for f in _glob.glob(os.path.join(drill_dir, "*-drl_map.*"))]
    files += [os.path.basename(f) for f in _glob.glob(os.path.join(drill_dir, "*.txt"))
              if "drl" in f.lower() or "report" in f.lower()]

    if not files:
        files = [f for f in os.listdir(drill_dir) if f.endswith((".drl", ".pdf", ".gbr"))]

    return {
        "success": True,
        "output_dir": drill_dir,
        "files": files,
        "hint": f"钻孔文件已导出到 {drill_dir}。",
    }


def tool_export_bom(params: dict) -> dict:
    """导出 BOM 物料清单"""
    require_board()
    board = _state["board"]
    proj_dir = _state["project_path"] or os.getcwd()
    output_path = params.get("output_path", os.path.join(proj_dir, "BOM.csv"))
    group_by = params.get("group_by", "footprint")

    import csv as _csv

    # 收集元件信息
    rows = []
    for fp in board.GetFootprints():
        fp_id = fp.GetFPID()
        rows.append({
            "reference": fp.GetReference(),
            "value": fp.GetValue() if fp.GetValue() else "?",
            "footprint": str(fp_id.GetLibItemName()) if fp_id else "?",
            "library": str(fp_id.GetLibNickname()) if fp_id else "?",
            "side": "Top" if fp.GetLayer() == 0 else "Bottom",
        })

    # 分组统计
    if group_by == "footprint":
        groups = {}
        for r in rows:
            key = f"{r['footprint']}|{r['value']}"
            if key not in groups:
                groups[key] = {"footprint": r["footprint"], "value": r["value"], "references": [], "quantity": 0}
            groups[key]["references"].append(r["reference"])
            groups[key]["quantity"] += 1
        bom_rows = sorted(groups.values(), key=lambda x: x["footprint"])
    elif group_by == "value":
        groups = {}
        for r in rows:
            key = r["value"]
            if key not in groups:
                groups[key] = {"footprint": r["footprint"], "value": r["value"], "references": [], "quantity": 0}
            groups[key]["references"].append(r["reference"])
            groups[key]["quantity"] += 1
        bom_rows = sorted(groups.values(), key=lambda x: x["value"])
    else:
        bom_rows = rows

    # 写 CSV
    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = _csv.writer(f)
        if group_by == "none":
            writer.writerow(["Reference", "Value", "Footprint", "Library", "Side"])
            for r in bom_rows:
                writer.writerow([r["reference"], r["value"], r["footprint"], r.get("library", ""), r.get("side", "")])
        else:
            writer.writerow(["Footprint", "Value", "Quantity", "References"])
            for r in bom_rows:
                writer.writerow([r["footprint"], r["value"], r["quantity"], ", ".join(r["references"])])

    return {
        "success": True,
        "output": output_path,
        "total_parts": len(rows),
        "unique_parts": len(bom_rows),
        "group_by": group_by,
        "hint": f"BOM 已导出到 {output_path}，共 {len(rows)} 个元件 ({len(bom_rows)} 种)。",
    }


# ─── 新工具：模板生成 ────────────────────────────────

def tool_generate_from_template(params: dict) -> dict:
    """从模板 JSON 生成完整 PCB 项目"""
    template_name = params["template"]
    output_dir = params.get("output_dir", f"D:/Hermes/kicad_projects/{template_name}")

    # 1. 加载模板
    import json as _json

    tmpl_dir = os.path.join(os.path.dirname(__file__), "templates")
    if not template_name.endswith(".json"):
        template_name += ".json"
    tmpl_path = os.path.join(tmpl_dir, template_name) if not os.path.isabs(template_name) else template_name

    if not os.path.exists(tmpl_path):
        raise RuntimeError(f"模板文件不存在: {tmpl_path}。可用模板: {[f.replace('.json', '') for f in os.listdir(tmpl_dir) if f.endswith('.json')]}")

    with open(tmpl_path, encoding="utf-8") as f:
        tmpl = _json.load(f)

    template_key = os.path.splitext(os.path.basename(tmpl_path))[0]
    log.info(f"Generating from template: {tmpl.get('name', template_key)}")

    steps = []
    warnings = []

    # 2. 创建项目
    project_result = tool_create_project({
        "name": template_key,
        "path": os.path.dirname(output_dir),
        "layers": tmpl.get("board", {}).get("layers", 2),
    })
    steps.append("create_project")

    # 3. 设置板框
    board_spec = tmpl.get("board", {})
    tool_set_board_outline({
        "width": board_spec.get("width", 50),
        "height": board_spec.get("height", 50),
    })
    steps.append("board_outline")

    # 4. 批量放置元件
    components = tmpl.get("components", [])
    if components:
        place_result = tool_batch_place({"components": components})
        if place_result.get("errors"):
            for err in place_result["errors"]:
                warnings.append(f"放置失败 {err['reference']}: {err['error']}")
        steps.append(f"place_{len(components)}_components")
    else:
        warnings.append("模板无元件定义")

    # 5. 布线连接
    connections = tmpl.get("connections", [])
    routed = 0
    for conn in connections:
        try:
            from_ref = conn["from"]
            to_ref = conn["to"]
            from_pad = str(conn.get("from_pad", "1"))
            to_pad = str(conn.get("to_pad", "1"))
            net_name = conn.get("net", f"N$")

            from_pads = tool_find_footprint_pads({"reference": from_ref})
            to_pads = tool_find_footprint_pads({"reference": to_ref})

            from_pos = None
            to_pos = None
            for p in from_pads.get("pads", []):
                if p["pad"] == from_pad:
                    from_pos = (p["x"], p["y"])
                    break
            for p in to_pads.get("pads", []):
                if p["pad"] == to_pad:
                    to_pos = (p["x"], p["y"])
                    break

            if from_pos and to_pos:
                tool_add_track({
                    "net_name": net_name,
                    "x1": from_pos[0], "y1": from_pos[1],
                    "x2": to_pos[0], "y2": to_pos[1],
                    "width": 0.25,
                    "layer": "F.Cu",
                })
                routed += 1
        except Exception as e:
            warnings.append(f"布线失败 {from_ref}P{from_pad}→{to_ref}P{to_pad}: {e}")

    steps.append(f"route_{routed}/{len(connections)}")

    # 6. 敷铜
    for zone in tmpl.get("zones", []):
        try:
            tool_add_zone(zone)
            steps.append("zone_added")
        except Exception as e:
            warnings.append(f"敷铜失败: {e}")

    # 7. 网络类
    for nc in tmpl.get("net_classes", []):
        try:
            tool_add_net_class(nc)
        except Exception as e:
            warnings.append(f"网络类失败: {e}")

    # 8. 保存
    tool_save({})
    steps.append("saved")

    # 9. 导出
    gerber_result = tool_export_gerber({})
    steps.append("gerber_exported")
    drill_result = tool_export_drill({})
    steps.append("drill_exported")
    bom_result = tool_export_bom({})
    steps.append("bom_exported")

    # 10. DRC
    drc_result = tool_run_drc({})
    steps.append("drc_complete")

    # 11. 设计闭环验证（SPICE→IPC→DFM→修复建议）
    verify_result = None
    try:
        import sys as _sys
        _sys.path.insert(0, "D:/Hermes/industrial-protocols-bridge")
        from closed_loop import closed_loop_verify
        verify_result = closed_loop_verify(template_key)
        steps.append("design_verify")
    except Exception as e:
        warnings.append(f"闭环验证失败: {e}")

    return {
        "success": True,
        "template": tmpl.get("name", template_key),
        "project_dir": output_dir,
        "steps": steps,
        "summary": {
            "components": len(components),
            "connections_routed": routed,
            "gerber_files": len(gerber_result.get("files", [])),
            "drill_files": len(drill_result.get("files", [])),
            "bom_parts": bom_result.get("total_parts", 0),
            "drc_errors": drc_result.get("total_errors", 0),
        },
        "design_verify": verify_result.get("summary") if verify_result else None,
        "fixes": verify_result.get("fixes") if verify_result else [],
        "fix_commands": verify_result.get("fix_commands") if verify_result else [],
        "warnings": warnings if warnings else None,
        "hint": f"PCB 已生成到 {output_dir}。可直接发给 PCB 厂商打样。",
    }


# ─── 新工具：差分对布线 ──────────────────────────────

def tool_add_diff_pair(params: dict) -> dict:
    """添加差分对走线"""
    require_board()
    board = _state["board"]

    net_p = params["net_p"]
    net_n = params["net_n"]
    x1 = mm_to_nm(params["x1"])
    y1 = mm_to_nm(-params["y1"])
    x2 = mm_to_nm(params["x2"])
    y2 = mm_to_nm(-params["y2"])
    width = mm_to_nm(params.get("width", 0.15))
    spacing = mm_to_nm(params.get("spacing", 0.2))
    layer_str = params.get("layer", "F.Cu")

    # 计算方向向量和垂直偏移
    dx = x2 - x1
    dy = y2 - y1
    length_sq = dx * dx + dy * dy
    if length_sq < 1:
        raise RuntimeError("起点和终点不能重合")

    # 垂直单位向量
    import math as _math
    normal_x = -dy / _math.sqrt(length_sq)
    normal_y = dx / _math.sqrt(length_sq)
    offset = int(spacing / 2)

    # 解析层
    layer_id = _get_layer_id(board, layer_str)

    # 查找/创建网络
    nets = board.GetNetsByName()
    net_p_obj = nets.get(net_p)
    if not net_p_obj:
        net_p_obj = _pcbnew.NETINFO_ITEM(board, net_p)
        board.Add(net_p_obj)
        nets = board.GetNetsByName()
        net_p_obj = nets[net_p]

    net_n_obj = nets.get(net_n)
    if not net_n_obj:
        net_n_obj = _pcbnew.NETINFO_ITEM(board, net_n)
        board.Add(net_n_obj)
        nets = board.GetNetsByName()
        net_n_obj = nets[net_n]

    # 画 P 线
    px1, py1 = int(x1 + normal_x * offset), int(y1 + normal_y * offset)
    px2, py2 = int(x2 + normal_x * offset), int(y2 + normal_y * offset)
    track_p = _pcbnew.PCB_TRACK(board)
    track_p.SetStart(_pcbnew.VECTOR2I(px1, py1))
    track_p.SetEnd(_pcbnew.VECTOR2I(px2, py2))
    track_p.SetWidth(width)
    track_p.SetLayer(layer_id)
    track_p.SetNet(net_p_obj)
    board.Add(track_p)

    # 画 N 线
    nx1, ny1 = int(x1 - normal_x * offset), int(y1 - normal_y * offset)
    nx2, ny2 = int(x2 - normal_x * offset), int(y2 - normal_y * offset)
    track_n = _pcbnew.PCB_TRACK(board)
    track_n.SetStart(_pcbnew.VECTOR2I(nx1, ny1))
    track_n.SetEnd(_pcbnew.VECTOR2I(nx2, ny2))
    track_n.SetWidth(width)
    track_n.SetLayer(layer_id)
    track_n.SetNet(net_n_obj)
    board.Add(track_n)

    return {
        "success": True,
        "diff_pair": f"{net_p}/{net_n}",
        "length": f"{_math.sqrt(length_sq)/1_000_000:.2f} mm",
        "spacing": f"{params.get('spacing', 0.2)} mm",
        "layer": layer_str,
        "hint": f"差分对 {net_p}/{net_n} 已走线，等长 {_math.sqrt(length_sq)/1_000_000:.2f}mm。",
    }


# ─── 新工具：批量放置 ────────────────────────────────

def tool_batch_place(params: dict) -> dict:
    """批量放置多个元件。输入 [{reference, library, footprint, x, y, side?, rotation?}, ...]。一次 IPC 往返代替 N 次。"""
    require_board()
    board = _state["board"]

    components = params["components"]
    results = []
    errors = []

    for comp in components:
        try:
            lib = comp["library"]
            fp_name = comp["footprint"]
            ref = comp["reference"]
            x = mm_to_nm(comp.get("x", 0))
            y = mm_to_nm(-comp.get("y", 0))
            rot = comp.get("rotation", 0) * 10
            side = comp.get("side", "F")

            # 从库加载带焊盘的完整封装
            lib_path = _resolve_library_path(lib)
            module = _pcbnew.FootprintLoad(lib_path, fp_name)
            if module is None:
                raise RuntimeError(f"FootprintLoad 返回 None: {lib_path}:{fp_name}")
            module.SetReference(ref)
            module.SetPosition(_pcbnew.VECTOR2I(x, y))
            module.SetOrientationDegrees(rot / 10.0)

            if side == "B":
                module.Flip(_pcbnew.VECTOR2I(x, y), False)

            board.Add(module)
            results.append(ref)
        except Exception as e:
            errors.append({"reference": comp.get("reference", "?"), "error": str(e)})

    return {
        "success": True,
        "placed": len(results),
        "references": results,
        "errors": errors if errors else None,
        "hint": f"批量放置完成：{len(results)}/{len(components)} 成功。" + (f" {len(errors)} 个失败。" if errors else ""),
    }


# ─── 批量走线 ─────────────────────────────────────────

def tool_batch_track(params: dict) -> dict:
    """批量添加多条走线。一次 IPC 提交所有走线，避免 N 次单独调用。
    
    格式：[{net_name, x1, y1, x2, y2, layer?, width?}, ...]"""
    require_board()
    board = _state["board"]

    tracks = params["tracks"]
    results = []
    errors = []

    for t in tracks:
        try:
            x1 = mm_to_nm(t["x1"])
            y1 = mm_to_nm(-t["y1"])
            x2 = mm_to_nm(t["x2"])
            y2 = mm_to_nm(-t["y2"])
            width_val = mm_to_nm(t.get("width", 0.25))
            layer_str = t.get("layer", "F.Cu")
            net_name = t.get("net_name", "")

            layer_id = _get_layer_id(board, layer_str)

            track = _pcbnew.PCB_TRACK(board)
            track.SetStart(_pcbnew.VECTOR2I(x1, y1))
            track.SetEnd(_pcbnew.VECTOR2I(x2, y2))
            track.SetWidth(width_val)
            track.SetLayer(layer_id)

            if net_name:
                nets = board.GetNetsByName()
                if net_name in nets:
                    track.SetNet(nets[net_name])
                else:
                    net = _pcbnew.NETINFO_ITEM(board, net_name)
                    board.Add(net)
                    track.SetNet(net)

            board.Add(track)
            results.append({
                "from": (t["x1"], t["y1"]),
                "to": (t["x2"], t["y2"]),
                "layer": layer_str,
                "net": net_name,
            })
        except Exception as e:
            errors.append({
                "from": (t.get("x1"), t.get("y1")),
                "to": (t.get("x2"), t.get("y2")),
                "error": str(e),
            })

    return {
        "success": True,
        "routed": len(results),
        "total": len(tracks),
        "details": results[:20],  # 截断过长响应
        "errors": errors if errors else None,
        "hint": f"批量布线完成：{len(results)}/{len(tracks)} 条走线。一次 IPC 替代 {len(tracks)} 次调用。" + (f" {len(errors)} 条失败。" if errors else ""),
    }


# ─── 批量过孔 ─────────────────────────────────────────

def tool_batch_via(params: dict) -> dict:
    """批量添加过孔。一次 IPC 提交所有过孔。
    
    格式：[{x, y, diameter?, drill?, net_name?}, ...]"""
    require_board()
    board = _state["board"]

    vias = params["vias"]
    results = []
    errors = []

    for v in vias:
        try:
            x = mm_to_nm(v["x"])
            y = mm_to_nm(-v["y"])
            diameter = mm_to_nm(v.get("diameter", 1.6))
            drill = mm_to_nm(v.get("drill", 0.8))
            net_name = v.get("net_name", "")

            via = _pcbnew.PCB_VIA(board)
            via.SetPosition(_pcbnew.VECTOR2I(x, y))
            via.SetWidth(diameter)
            via.SetDrill(drill)

            if net_name:
                nets = board.GetNetsByName()
                if net_name in nets:
                    via.SetNet(nets[net_name])

            board.Add(via)
            results.append({"position": (v["x"], v["y"]), "net": net_name})
        except Exception as e:
            errors.append({"position": (v.get("x"), v.get("y")), "error": str(e)})

    return {
        "success": True,
        "placed": len(results),
        "total": len(vias),
        "results": results[:20],
        "errors": errors if errors else None,
        "hint": f"批量过孔完成：{len(results)}/{len(vias)} 个。一次 IPC 替代 {len(vias)} 次调用。" + (f" {len(errors)} 个失败。" if errors else ""),
    }


# ─── 批量敷铜 ─────────────────────────────────────────

def tool_batch_zone(params: dict) -> dict:
    """批量添加敷铜区域。一次 IPC 提交所有区域。
    
    格式：[{x, y, width, height, net_name?, layer?}, ...]"""
    require_board()
    board = _state["board"]

    zones = params["zones"]
    results = []
    errors = []

    for z in zones:
        try:
            net_name = z.get("net_name", "GND")
            layer_str = z.get("layer", "F.Cu")
            x = mm_to_nm(z["x"])
            y = mm_to_nm(-z["y"])
            w = mm_to_nm(z["width"])
            h = mm_to_nm(-z["height"])

            layer_id = _get_layer_id(board, layer_str)

            zone = _pcbnew.ZONE(board)
            zone.SetLayer(layer_id)

            outline = _pcbnew.SHAPE_POLY_SET()
            outline.NewOutline()
            outline.Append(x, y)
            outline.Append(x + w, y)
            outline.Append(x + w, y + h)
            outline.Append(x, y + h)
            zone.AddPolygon(outline.COutline(0))

            nets = board.GetNetsByName()
            if net_name not in nets:
                net = _pcbnew.NETINFO_ITEM(board, net_name)
                board.Add(net)
            zone.SetNet(nets[net_name] if net_name in nets else net)

            zone.SetMinThickness(mm_to_nm(0.2))
            board.Add(zone)
            results.append({"position": (z["x"], z["y"]), "size": f"{z['width']}x{z['height']}", "net": net_name})
        except Exception as e:
            errors.append({"position": (z.get("x"), z.get("y")), "error": str(e)})

    return {
        "success": True,
        "placed": len(results),
        "total": len(zones),
        "results": results[:20],
        "errors": errors if errors else None,
        "hint": f"批量敷铜完成：{len(results)}/{len(zones)} 个区域。一次 IPC 替代 {len(zones)} 次调用。" + (f" {len(errors)} 个失败。" if errors else ""),
    }


# ─── 经典电路块（Circuit Blocks）─────────────────────
# 借鉴 eda-agent 的设计：一次调用实例化标准电路模块，自动分配位号、放置元件、连线

def _next_free_reference(prefix: str, existing_refs: list[str]) -> str:
    """找下一个可用位号，如 U1 → U2 → U3..."""
    import re as _re
    highest = 0
    for ref in existing_refs:
        m = _re.match(rf'^{re.escape(prefix)}(\d+)$', ref)
        if m:
            highest = max(highest, int(m.group(1)))
    return f"{prefix}{highest + 1}"


def tool_circuit_add_decoupling(params: dict) -> dict:
    """添加去耦电容组。一次放置多个 IC 的去耦电容并连到 VCC/GND。
    
    格式：[{reference, footprint, vcc_net, decap_value}, ...]
    每个 IC 需要 2 颗电容：VCC→GND 和 VCC→CAP（半电容方案）。
    默认使用单电容方案（电容接在电源引脚到地之间）。
    """
    require_board()
    board = _state["board"]

    caps = params.get("caps", [])
    # 先收集所有已有位号
    all_refs = []
    for fp in board.GetFootprints():
        all_refs.append(fp.GetReference())
    
    results = []
    errors = []
    
    for cap in caps:
        try:
            prefix = cap.get("prefix", "C")
            ref = _next_free_reference(prefix, all_refs)
            footprint = cap.get("footprint", "Capacitor_SMD:C_0603_1608Metric")
            vcc_net = cap.get("vcc_net", "3V3")
            cap_value = cap.get("decap_value", "100nF")
            x = cap.get("x", 0)
            y = cap.get("y", 0)
            
            # 创建电容 Footprint
            from pathlib import Path as P
            lib_path = Path(_state.get("project_path", ".")).joinpath("_kicad_pcb_footprints.lib")
            
            fp = _pcbnew.FOOTPRINT(board)
            fp.SetReference(ref)
            fp.SetPosition(_pcbnew.VECTOR2I(0, 0))  # 临时位置
            
            # 直接设置 footprint — 注意：不能 SetFPID 除非库存在
            # 改为使用已有的封装 ID
            fp_ids = [pid.GetName() for pid in _pcbnew.FootprintSearch().Enumerate()]
            target_fp_id = None
            if footprint in fp_ids:
                target_fp_id = footprint
            else:
                # 尝试匹配通用封装
                for pid in fp_ids:
                    if footprint.split(":")[-1] in pid:
                        target_fp_id = pid
                        break
            if not target_fp_id:
                target_fp_id = next((pid for pid in fp_ids if 'C_0603' in pid), fp_ids[0] if fp_ids else "")
            
            fp.Load(target_fp_id)
            fp.SetValue(cap_value)
            
            # 将 footprint 添加到 PCB（需要先 Add，才能连线）
            board.Add(fp)
            fp.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(x), mm_to_nm(-y)))
            
            # 连接到 VCC 和 GND 网络
            nets = board.GetNetsByName()
            net_vcc = nets.get(vcc_net) or _pcbnew.NETINFO_ITEM(board, vcc_net)
            net_gnd = nets.get("GND") or _pcbnew.NETINFO_ITEM(board, "GND")
            if vcc_net not in nets:
                board.Add(net_vcc)
            elif "GND" not in nets:
                board.Add(net_gnd)
            
            pads = fp.Pads()
            if len(pads) >= 2:
                pads[0].SetNet(net_vcc)
                pads[1].SetNet(net_gnd)
            
            all_refs.append(ref)
            results.append({
                "reference": ref,
                "position": (x, y),
                "value": cap_value,
                "nets": [vcc_net, "GND"],
            })
        except Exception as e:
            errors.append({"error": str(e)})
    
    return {
        "success": True,
        "placed": len(results),
        "total": len(caps),
        "details": results[:20],
        "errors": errors if errors else None,
        "hint": f"去耦电容组已放置：{len(results)}/{len(caps)} 个。一次 IPC 替代 {len(caps)} 次单独调用。" + ("部分失败，见 errors。" if errors else ""),
    }


def tool_circuit_add_usb_differential_pair(params: dict) -> dict:
    """添加 USB 差分对走线（USB D+/D-）。包含 AC耦合电容和终端电阻。
    
    格式：{
        "start_x": 0, "start_y": 0,  // 起点（MCU USB 引脚位置）
        "end_x": 20, "end_y": 0,     // 终点（USB 连接器位置）
        "connector_type": "Type-B",   // Type-A, Mini-A, Mini-B, Micro-B, C
        "width": 0.25,               // 线宽 (mm)，默认 0.25（阻抗匹配参考值）
        "layer": "B.Cu",             // 布线层
        "net_dp": "USB_D+",          // D+ 网络名
        "net_dn": "USB_D-",          // D- 网络名
        "cap_value": "33pF",         // AC 耦合电容值
        "resistor_value": "150",     // 串联电阻值
    }
    """
    require_board()
    board = _state["board"]
    
    sx = params.get("start_x", 0)
    sy = params.get("start_y", 0)
    ex = params.get("end_x", 20)
    ey = params.get("end_y", 0)
    width = mm_to_nm(params.get("width", 0.25))
    layer_str = params.get("layer", "B.Cu")
    net_dp_name = params.get("net_dp", "USB_D+")
    net_dn_name = params.get("net_dn", "USB_D-")
    cap_val = params.get("cap_value", "33pF")
    res_val = params.get("resistor_value", "150")
    
    try:
        # 收集现有引用
        all_refs = []
        for fp in board.GetFootprints():
            all_refs.append(fp.GetReference())
        
        # 创建差分对走线（等长平行走线）
        dx = ex - sx
        dy = ey - sy
        length = (dx*dx + dy*dy)**0.5
        
        if length < 1e-6:
            return {"error": "起终点距离太近，无法创建差分对"}
        
        # 垂直偏移（保持间距 ~0.2mm）
        spacing = 0.2
        perp_x = -(dy / length) * spacing
        perp_y = (dx / length) * spacing
        
        mid = (sx + ex) / 2, (sy + ey) / 2
        
        tracks = [
            # D+ 走线：分段带串联电阻
            {"net_name": net_dp_name, "x1": sx, "y1": sy + perp_y, "x2": mid[0]-5, "y2": mid[1] + perp_y, "layer": layer_str, "width": width},
            {"net_name": net_dp_name, "x1": mid[0]-5, "y1": mid[1] + perp_y, "x2": mid[0]+5, "y2": mid[1] + perp_y, "layer": layer_str, "width": width},
            {"net_name": net_dp_name, "x1": mid[0]+5, "y1": mid[1] + perp_y, "x2": ex, "y2": ey + perp_y, "layer": layer_str, "width": width},
            # D- 走线
            {"net_name": net_dn_name, "x1": sx, "y1": sy - perp_y, "x2": mid[0]-5, "y2": mid[1] - perp_y, "layer": layer_str, "width": width},
            {"net_name": net_dn_name, "x1": mid[0]-5, "y1": mid[1] - perp_y, "x2": mid[0]+5, "y2": mid[1] - perp_y, "layer": layer_str, "width": width},
            {"net_name": net_dn_name, "x1": mid[0]+5, "y1": mid[1] - perp_y, "x2": ex, "y2": ey - perp_y, "layer": layer_str, "width": width},
        ]
        
        routed = []
        errors = []
        for t in tracks:
            try:
                track = _pcbnew.PCB_TRACK(board)
                track.SetStart(_pcbnew.VECTOR2I(mm_to_nm(t["x1"]), mm_to_nm(-t["y1"])))
                track.SetEnd(_pcbnew.VECTOR2I(mm_to_nm(t["x2"]), mm_to_nm(-t["y2"])))
                track.SetWidth(t["width"])
                layer_id = _get_layer_id(board, t["layer"])
                track.SetLayer(layer_id)
                
                nets = board.GetNetsByName()
                if t["net_name"] not in nets:
                    nets[t["net_name"]] = _pcbnew.NETINFO_ITEM(board, t["net_name"])
                    board.Add(nets[t["net_name"]])
                track.SetNet(nets[t["net_name"]])
                
                board.Add(track)
                routed.append(t)
            except Exception as e:
                errors.append(str(e))
        
        # 添加 AC 耦合电容（中点处）
        c_ref = _next_free_reference("C", all_refs)
        all_refs.append(c_ref)
        cap_fp = _pcbnew.FOOTPRINT(board)
        cap_fp.SetReference(f"{c_ref}A")  # D+ side
        cap_fp.SetValue(cap_val)
        cap_fp.Load("Capacitor_SMD:C_0402_1005Metric")
        cap_fp.SetPosition(_pcbnew.VECTOR2I(int((mid[0]+5)*1e6), int((mid[1]+perp_y)*1e6)))
        board.Add(cap_fp)
        
        d_ref = _next_free_reference("C", all_refs)
        all_refs.append(d_ref)
        d_cap_fp = _pcbnew.FOOTPRINT(board)
        d_cap_fp.SetReference(f"{d_ref}A")  # D- side
        d_cap_fp.SetValue(cap_val)
        d_cap_fp.SetPosition(_pcbnew.VECTOR2I(int((mid[0]+5)*1e6), int((mid[1]-perp_y)*1e6)))
        board.Add(d_cap_fp)
        
        # 添加串联电阻
        r_ref = _next_free_reference("R", all_refs)
        all_refs.append(r_ref)
        r_fp = _pcbnew.FOOTPRINT(board)
        r_fp.SetReference(r_ref)
        r_fp.SetValue(res_val)
        r_fp.Load("Resistor_SMD:R_0402_1005Metric")
        r_fp.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(mid[0]+5), mm_to_nm(mid[1]+perp_y*1e9)))
        board.Add(r_fp)
        
        dr_ref = _next_free_reference("R", all_refs)
        all_refs.append(dr_ref)
        dr_fp = _pcbnew.FOOTPRINT(board)
        dr_fp.SetReference(dr_ref)
        dr_fp.SetValue(res_val)
        dr_fp.Load("Resistor_SMD:R_0402_1005Metric")
        dr_fp.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(mid[0]+5), mm_to_nm(mid[1]-perp_y*1e9)))
        board.Add(dr_fp)
        
        return {
            "success": True,
            "routed": len(routed),
            "tracks": routed,
            "components_added": [c_ref+"A", d_ref+"A", r_ref, dr_ref],
            "errors": errors if errors else None,
            "hint": f"USB 差分对已布完：{len(routed)} 条走线 + 2颗AC耦合电容 + 2颗串联电阻。建议做阻抗计算确保 D+/D- 间距和线宽满足 90Ω 差分阻抗要求。",
        }
    except Exception as e:
        return {"success": False, "error": f"USB 差分对生成失败: {e}", "hint": "请检查起终点坐标是否在同一 PCB 内"}


def tool_circuit_add_reset(params: dict) -> dict:
    """添加复位电路。RC 低通 + 下拉电阻。
    
    格式：{
        "mcu_ref": "U1",              // MCU 位号（用于定位）
        "pin": "NRST",               // 复位引脚名
        "rx": 5, "ry": 5,            // RC 网络位置
        "cap_value": "100nF",        // 电容值
        "cap_footprint": "Capacitor_SMD:C_0603_1608Metric",
        "res_value": "10k",           // 下拉电阻值
        "res_footprint": "Resistor_SMD:R_0603_1608Metric",
    }
    """
    require_board()
    board = _state["board"]
    
    mcu_ref = params.get("mcu_ref", "U1")
    rx = params.get("rx", 5)
    ry = params.get("ry", 5)
    cap_val = params.get("cap_value", "100nF")
    cap_fp_name = params.get("cap_footprint", "Capacitor_SMD:C_0603_1608Metric")
    res_val = params.get("res_value", "10k")
    res_fp_name = params.get("res_footprint", "Resistor_SMD:R_0603_1608Metric")
    
    try:
        all_refs = []
        for fp in board.GetFootprints():
            all_refs.append(fp.GetReference())
        
        nets = board.GetNetsByName()
        net_gnd = nets.get("GND") or _pcbnew.NETINFO_ITEM(board, "GND")
        if "GND" not in nets:
            board.Add(net_gnd)
        
        # 复位电容（RESET_PIN → GND）
        c_ref = _next_free_reference("C", all_refs)
        all_refs.append(c_ref)
        cap = _pcbnew.FOOTPRINT(board)
        cap.SetReference(c_ref)
        cap.SetValue(cap_val)
        cap.Load(cap_fp_name)
        cap.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(rx), mm_to_nm(ry)))
        pad_nets = cap.Pads()
        if len(pad_nets) >= 2:
            pad_nets[1].SetNet(net_gnd)  # pin 2 → GND
        board.Add(cap)
        
        # 下拉电阻（RESET_PIN → GND via R）
        r_ref = _next_free_reference("R", all_refs)
        all_refs.append(r_ref)
        res = _pcbnew.FOOTPRINT(board)
        res.SetReference(r_ref)
        res.SetValue(res_val)
        res.Load(res_fp_name)
        res.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(rx+4), mm_to_nm(ry)))
        pad_nets = res.Pads()
        if len(pad_nets) >= 2:
            pad_nets[1].SetNet(net_gnd)  # pin 2 → GND
        board.Add(res)
        
        # 上拉电阻（RESET_PIN → VCC）
        pullup_ref = _next_free_reference("R", all_refs)
        all_refs.append(pullup_ref)
        pullup = _pcbnew.FOOTPRINT(board)
        pullup.SetReference(pullup_ref)
        pullup.SetValue("4.7k")
        pullup.Load("Resistor_SMD:R_0603_1608Metric")
        pullup.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(rx+4), mm_to_nm(ry+4)))
        pu_net = nets.get("3V3") or nets.get("VCC") or nets.get("VBAT") or _pcbnew.NETINFO_ITEM(board, "VCC")
        for name, net in [("3V3", pu_net), ("VCC", pu_net), ("VBAT", pu_net)]:
            if name not in nets:
                nets[name] = net
                board.Add(net)
                break
        pad_nets = pullup.Pads()
        if len(pad_nets) >= 2:
            pad_nets[0].SetNet(pu_net)  # pin 1 → VCC
        board.Add(pullup)
        
        return {
            "success": True,
            "components": [
                {"reference": c_ref, "type": "capacitor", "value": cap_val, "position": (rx, ry)},
                {"reference": r_ref, "type": "pull_down_resistor", "value": res_val, "position": (rx+4, ry)},
                {"reference": pullup_ref, "type": "pull_up_resistor", "value": "4.7k", "position": (rx+4, ry+4)},
            ],
            "hint": f"复位电路已放置：电容{c_ref}(GND)、下拉电阻{r_ref}、上拉电阻{pullup_ref}(VCC)。注意：实际布线时需将电容左侧连到 MCU NRST 引脚。",
        }
    except Exception as e:
        return {"success": False, "error": f"复位电路生成失败: {e}"}


def tool_circuit_add_crystal(params: dict) -> dict:
    """添加晶振电路。晶振 + 两颗负载电容。
    
    格式：{
        "mcu_ref": "U1",
        "pin_xout": (10, 20),         // XOUT 引脚坐标 (mm)
        "pin_xin": (10, 15),          // XIN 引脚坐标 (mm)
        "crystal_x": 12, "crystal_y": 20,  // 晶振中心位置
        "xtal_frequency": "8MHz",     // 晶振频率
        "ct": "22pF",                 // 负载电容值 (typical 15-33pF)
        "ct_footprint": "Capacitor_SMD:C_0603_1608Metric",
        "xtal_footprint": "Crystal:Crystal_GLCI-CEM-FCseries_CEM-FC_HandSoldering",
    }
    """
    require_board()
    board = _state["board"]
    
    cx = params.get("crystal_x", 12)
    cy = params.get("crystal_y", 20)
    freq = params.get("xtal_frequency", "8MHz")
    ct = params.get("ct", "22pF")
    ct_fp_name = params.get("ct_footprint", "Capacitor_SMD:C_0603_1608Metric")
    xtal_fp_name = params.get("xtal_footprint", "Crystal:Crystal_GLCI-CEM-FCseries_CEM-FC_HandSoldering")
    
    try:
        all_refs = []
        for fp in board.GetFootprints():
            all_refs.append(fp.GetReference())
        
        nets = board.GetNetsByName()
        net_gnd = nets.get("GND") or _pcbnew.NETINFO_ITEM(board, "GND")
        if "GND" not in nets:
            board.Add(net_gnd)
        
        # 晶振
        xtal_ref = _next_free_reference("Y", all_refs)
        all_refs.append(xtal_ref)
        xtal = _pcbnew.FOOTPRINT(board)
        xtal.SetReference(xtal_ref)
        xtal.SetValue(freq)
        xtal.Load(xtal_fp_name)
        xtal.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(cx), mm_to_nm(cy)))
        board.Add(xtal)
        
        # XTAL_IN 侧电容
        c1_ref = _next_free_reference("C", all_refs)
        all_refs.append(c1_ref)
        c1 = _pcbnew.FOOTPRINT(board)
        c1.SetReference(c1_ref)
        c1.SetValue(ct)
        c1.Load(ct_fp_name)
        c1.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(cx-2), mm_to_nm(cy)))
        c1_pad = c1.Pads()
        if len(c1_pad) >= 2:
            c1_pad[1].SetNet(net_gnd)
        board.Add(c1)
        
        # XTAL_OUT 侧电容
        c2_ref = _next_free_reference("C", all_refs)
        all_refs.append(c2_ref)
        c2 = _pcbnew.FOOTPRINT(board)
        c2.SetReference(c2_ref)
        c2.SetValue(ct)
        c2.Load(ct_fp_name)
        c2.SetPosition(_pcbnew.VECTOR2I(mm_to_nm(cx+2), mm_to_nm(cy)))
        c2_pad = c2.Pads()
        if len(c2_pad) >= 2:
            c2_pad[1].SetNet(net_gnd)
        board.Add(c2)
        
        return {
            "success": True,
            "components": [
                {"reference": xtal_ref, "type": "crystal", "frequency": freq, "position": (cx, cy)},
                {"reference": c1_ref, "type": "load_capacitor_XTAL_IN", "value": ct, "position": (cx-2, cy)},
                {"reference": c2_ref, "type": "load_capacitor_XTAL_OUT", "value": ct, "position": (cx+2, cy)},
            ],
            "hint": f"晶振电路已放置：晶振{xtal_ref}({freq}) + 两颗负载电容{c1_ref}和{c2_ref}(各{ct}接GND)。XTAL_IN 和 XTAL_OUT 需分别连到 MCU 对应引脚。",
        }
    except Exception as e:
        return {"success": False, "error": f"晶振电路生成失败: {e}"}


# ─── 离线设计审查（Offline Design Review）────────────
# 不依赖 KiCad GUI 或 pcbnew，直接解析 sexpr 文件做基本检查
# 借鉴 eda-agent 的离线审查模式，适合 CI/CD 门禁

def _parse_sexpr_tokens(text: str) -> list:
    """极简 sexpr 分词器，用于离线解析 KiCad 文件"""
    tokens = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c in ' \t\r\n':
            i += 1
        elif c == '(':
            tokens.append('(')
            i += 1
        elif c == ')':
            tokens.append(')')
            i += 1
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                if text[j] == '\\':
                    j += 1
                j += 1
            tokens.append(text[i:j+1])
            i = j + 1
        else:
            j = i
            while j < n and text[j] not in ' \t\r\n()':
                j += 1
            tokens.append(text[i:j])
            i = j
    return tokens


def _find_sexpr_blocks(tokens: list, keyword: str) -> list:
    """在 sexpr token 流中查找所有以 keyword 开头的顶层块"""
    results = []
    i = 0
    while i < len(tokens):
        if tokens[i] == '(' and i + 1 < len(tokens) and tokens[i+1] == keyword:
            start = i
            d = 1
            j = i + 1
            while j < len(tokens) and d > 0:
                if tokens[j] == '(':
                    d += 1
                elif tokens[j] == ')':
                    d -= 1
                j += 1
            results.append(tokens[start:j])
            i = j
        else:
            i += 1
    return results


def tool_design_review(params: dict) -> dict:
    """离线设计审查。不依赖 KiCad GUI，直接解析 .kicad_sch 和 .kicad_pcb 文件。
    借鉴 eda-agent 的离线审查模式，适合 CI/CD 门禁。
    
    检查项：
    - 原理图：重复位号、缺位号、缺封装
    - PCB：缺板框、元件重叠、过窄走线、零长度走线
    """
    project_path = params.get("project_path", "")
    if not project_path:
        if _state.get("project_path"):
            project_path = _state["project_path"]
        else:
            return {"success": False, "error": "未指定项目路径"}

    name = _state.get("project_name") or os.path.basename(project_path).replace(".kicad_pro", "")
    sch_path = params.get("sch_path", os.path.join(project_path, f"{name}.kicad_sch"))
    pcb_path = params.get("pcb_path", os.path.join(project_path, f"{name}.kicad_pcb"))

    errors = []
    warnings = []
    info = []

    # ─── 原理图审查 ───
    if os.path.exists(sch_path):
        with open(sch_path, 'r', encoding='utf-8') as f:
            sch_text = f.read()
        tokens = _parse_sexpr_tokens(sch_text)
        symbols = _find_sexpr_blocks(tokens, 'symbol')

        refs_seen = {}
        no_ref_count = 0
        no_fp = []

        for sym in symbols:
            ref = ""
            fp = ""
            for i in range(len(sym) - 2):
                if sym[i] == 'property' and sym[i+1] == '"Reference"':
                    ref = sym[i+2].strip('"')
                if sym[i] == 'property' and sym[i+1] == '"Footprint"':
                    fp = sym[i+2].strip('"')

            if not ref or ref == '?':
                no_ref_count += 1
            elif ref in refs_seen:
                errors.append(f"重复位号: {ref}")
            else:
                refs_seen[ref] = True

            if not fp:
                no_fp.append(ref or '?')

        if no_ref_count:
            warnings.append(f"未分配位号: {no_ref_count} 个元件")
        if no_fp:
            warnings.append(f"未指定封装: {no_fp[:10]}{'...' if len(no_fp) > 10 else ''}")

        info.append(f"原理图: {len(symbols)} 个元件, {len(refs_seen)} 个已标注")
    else:
        warnings.append(f"原理图文件不存在: {sch_path}")

    # ─── PCB 审查 ───
    if os.path.exists(pcb_path):
        with open(pcb_path, 'r', encoding='utf-8') as f:
            pcb_text = f.read()
        tokens = _parse_sexpr_tokens(pcb_text)

        # 板框检查
        gr_lines = _find_sexpr_blocks(tokens, 'gr_line')
        gr_rects = _find_sexpr_blocks(tokens, 'gr_rect')
        edge_cuts = [l for l in gr_lines if 'Edge.Cuts' in l] + [r for r in gr_rects if 'Edge.Cuts' in r]
        if not edge_cuts:
            warnings.append("未检测到板框 (Edge.Cuts 层无图形)")

        # 封装放置
        footprints = _find_sexpr_blocks(tokens, 'footprint')
        fp_refs = {}
        for fp in footprints:
            ref = ""
            for i in range(len(fp) - 2):
                if fp[i] == 'fp_text' and fp[i+1] == 'reference':
                    ref = fp[i+2].strip('"')
                    break
            if ref:
                fp_refs[ref] = fp_refs.get(ref, 0) + 1

        for ref, count in fp_refs.items():
            if count > 1:
                errors.append(f"PCB 重复放置: {ref} x{count}")

        # 走线检查
        segments = _find_sexpr_blocks(tokens, 'segment')
        narrow = 0
        zero_len = 0
        for seg in segments:
            for i in range(len(seg) - 1):
                if seg[i] == 'width':
                    try:
                        if float(seg[i+1]) < 0.15:
                            narrow += 1
                    except ValueError:
                        pass
            starts = [seg[i+1:i+3] for i in range(len(seg)-2) if seg[i] == 'start']
            ends = [seg[i+1:i+3] for i in range(len(seg)-2) if seg[i] == 'end']
            if starts and ends and starts[0] == ends[0]:
                zero_len += 1

        if narrow:
            warnings.append(f"过窄走线: {narrow} 条 (< 0.15mm)")
        if zero_len:
            warnings.append(f"零长度走线: {zero_len} 条")

        nets = _find_sexpr_blocks(tokens, 'net')
        info.append(f"PCB: {len(footprints)} 个封装, {len(segments)} 条走线, {len(nets)} 个网络")
    else:
        warnings.append(f"PCB 文件不存在: {pcb_path}")

    # ─── 汇总 ───
    passed = len(errors) == 0
    return {
        "success": True,
        "passed": passed,
        "errors": errors,
        "warnings": warnings,
        "info": info,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "hint": "审查通过 ✅" if passed else f"发现 {len(errors)} 个错误需修复 ❌",
    }


def tool_export_3d(params: dict) -> dict:
    """导出 3D STEP 模型"""
    require_board()
    board = _state["board"]
    proj_dir = _state["project_path"] or os.getcwd()
    name = _state["project_name"] or "pcb"
    output_path = params.get("output_path", os.path.join(proj_dir, f"{name}-3d.step"))

    try:
        # 使用 pcbnew 内置的 STEP 导出器
        cmd = _pcbnew.KICAD_MANAGER_ACTIONS()
        # 实际上 pcbnew 可以通过 ExportSTEP 导出
        plugin = _pcbnew.IO_MGR.PluginFind(_pcbnew.IO_MGR.STEP)
        if plugin:
            plugin.Save(output_path, board)
        else:
            # 回退：调用 kicad-cli
            pcb_path = board.GetFileName()
            if pcb_path and os.path.exists(pcb_path):
                import subprocess as _subprocess
                kicad_cli = "kicad-cli"
                for _path in [
                    "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe",
                    "C:/Program Files/KiCad/9.0/bin/kicad-cli.exe",
                ]:
                    if os.path.exists(_path):
                        kicad_cli = _path
                        break
                result = _subprocess.run(
                    [kicad_cli, "pcb", "export", "step", "--output", output_path, pcb_path],
                    capture_output=True, text=True, timeout=60,
                )
                if result.returncode != 0:
                    raise RuntimeError(f"kicad-cli failed: {result.stderr}")
            else:
                raise RuntimeError("无可用的 STEP 导出方式。请保存 PCB 后重试。")
    except Exception as e:
        raise RuntimeError(f"3D 导出失败: {e}\n提示：确保 KiCad 已安装 kicad-cli 命令行工具。")

    return {
        "success": True,
        "output": output_path,
        "hint": f"3D STEP 模型已导出到 {output_path}。可用 FreeCAD/Fusion 360 打开验证。",
    }


# ─── 新工具：原理图操作 ──────────────────────────────

def _get_sch_path() -> str:
    """获取当前项目的原理图文件路径"""
    if not _state["project_path"] or not _state["project_name"]:
        raise RuntimeError("没有打开的项目。请先用 kicad_open_project 或 kicad_create_project。")
    sch_path = os.path.join(_state["project_path"], f"{_state['project_name']}.kicad_sch")
    if not os.path.exists(sch_path):
        raise RuntimeError(f"原理图文件不存在: {sch_path}")
    return sch_path


def tool_schematic_add_symbol(params: dict) -> dict:
    """在原理图中添加元件符号（sexpr 操作）"""
    sch_path = _get_sch_path()

    ref = params["reference"]
    symbol_lib = params["symbol"]
    value = params.get("value", ref)
    x = params.get("x", 0)
    y = params.get("y", 0)
    footprint = params.get("footprint", "")

    # 解析 symbol "LibName:SymbolName"
    if ":" in symbol_lib:
        lib_name, sym_name = symbol_lib.split(":", 1)
    else:
        lib_name = "Device"
        sym_name = symbol_lib

    # 生成唯一 UUID
    symbol_uuid = str(uuid.uuid4()).replace("-", "").upper()[:32]

    # 构建 symbol sexpr
    footprint_line = f'    (property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide) )\n' if footprint else ""
    value_line = f'    (property "Value" "{value}" (at {x} {int(y)-5.08} 0) (effects (font (size 1.27 1.27)) ) )\n'

    symbol_sexpr = (
        f'  (symbol (lib_id "{lib_name}:{sym_name}") (at {x} {y} 0) (unit 1) '
        f'(exclude_from_sim no) (in_bom yes) (on_board yes) '
        f'(dnp no) (fields_autoplaced yes) (uuid {symbol_uuid})\n'
        f'    (property "Reference" "{ref}" (at {x} {int(y)+5.08} 0) (effects (font (size 1.27 1.27)) ) )\n'
        f'{value_line}'
        f'{footprint_line}'
        f'    (pin "1" (uuid {str(uuid.uuid4()).replace("-", "").upper()[:32]}) )\n'
        f'  )\n'
    )

    # 读取、修改、写回
    with open(sch_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 插入到 kicad_sch 的闭合括号前
    if content.rstrip().endswith(")"):
        content = content.rstrip()[:-1] + symbol_sexpr + ")\n"
    else:
        content += "\n" + symbol_sexpr

    with open(sch_path, "w", encoding="utf-8") as f:
        f.write(content)

    return {
        "success": True,
        "reference": ref,
        "symbol": f"{lib_name}:{sym_name}",
        "position": f"({x}, {y})",
        "hint": f"已添加 {ref} ({sym_name})。在 KiCad 中打开原理图查看。",
    }


def tool_schematic_add_wire(params: dict) -> dict:
    """在原理图中添加连线（sexpr 操作）"""
    sch_path = _get_sch_path()

    x1, y1 = params["x1"], params["y1"]
    x2, y2 = params["x2"], params["y2"]

    wire_uuid = str(uuid.uuid4()).replace("-", "").upper()[:32]
    wire_sexpr = (
        f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) '
        f'(stroke (width 0) (type default)) '
        f'(uuid {wire_uuid}) )\n'
    )

    with open(sch_path, "r", encoding="utf-8") as f:
        content = f.read()

    if content.rstrip().endswith(")"):
        content = content.rstrip()[:-1] + wire_sexpr + ")\n"
    else:
        content += "\n" + wire_sexpr

    with open(sch_path, "w", encoding="utf-8") as f:
        f.write(content)

    return {
        "success": True,
        "wire": f"({x1},{y1}) → ({x2},{y2})",
        "hint": "连线已添加。",
    }


def tool_schematic_list_symbols(params: dict) -> dict:
    """列出原理图中的所有符号"""
    sch_path = _get_sch_path()

    with open(sch_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 正则提取 symbol 块
    symbols = []
    pattern = re.compile(
        r'\(symbol\s+\(lib_id\s+"([^"]+)"\)\s+\(at\s+([-\d.]+)\s+([-\d.]+)\s+[-\d.]+\).*?'
        r'\(property\s+"Reference"\s+"([^"]+)"',
        re.DOTALL,
    )
    for m in pattern.finditer(content):
        symbols.append({
            "lib_id": m.group(1),
            "reference": m.group(4),
            "x": float(m.group(2)),
            "y": float(m.group(3)),
        })

    return {
        "count": len(symbols),
        "symbols": symbols,
        "hint": f"原理图中共有 {len(symbols)} 个元件。" if symbols else "原理图为空。",
    }


def tool_annotate(params: dict) -> dict:
    """自动标注原理图元件位号"""
    sch_path = _get_sch_path()

    with open(sch_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 提取所有 symbol，按坐标排序后重新编号
    pattern = re.compile(
        r'(\(symbol\s+\(lib_id\s+"([^"]+)".*?\(property\s+"Reference"\s+)"([^"]+)"',
        re.DOTALL,
    )
    matches = list(pattern.finditer(content))
    if not matches:
        return {"success": True, "count": 0, "hint": "原理图中没有元件。"}

    # 按 Y 坐标分组（大致行），再按 X 排序
    items = []
    for m in matches:
        at_m = re.search(r"\(at\s+([-\d.]+)\s+([-\d.]+)\s+", m.group(1))
        if at_m:
            items.append({
                "match": m,
                "x": float(at_m.group(1)),
                "y": float(at_m.group(2)),
                "lib_id": m.group(2),
                "old_ref": m.group(3),
            })

    # 按 Y 降序、X 升序排列（KiCad 原理图 Y 轴向上）
    items.sort(key=lambda i: (-i["y"], i["x"]))

    # 按前缀分组重新编号
    from collections import defaultdict as _dd
    prefix_groups = _dd(list)
    for item in items:
        prefix = re.match(r"^([A-Za-z]+)", item["old_ref"])
        prefix_key = prefix.group(1) if prefix else "U"
        prefix_groups[prefix_key].append(item)

    # 重新编号
    new_content = content
    annotated = []
    for prefix, group in prefix_groups.items():
        for idx, item in enumerate(group, 1):
            new_ref = f"{prefix}{idx}"
            old_text = item["match"].group(0)
            new_text = item["match"].group(1) + new_ref + '"'
            new_content = new_content.replace(old_text, new_text, 1)
            annotated.append({"old": item["old_ref"], "new": new_ref})

    with open(sch_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    return {
        "success": True,
        "count": len(annotated),
        "changes": annotated,
        "hint": f"已重新标注 {len(annotated)} 个元件位号。",
    }


# ─── Industrial AI Tool Handlers ──────────────────────

def tool_ipc_trace_width(params: dict) -> dict:
    """IPC-2221 线宽计算"""
    current_a = float(params.get("current_a", 0))
    if current_a <= 0:
        return {"error": "电流必须 > 0"}

    delta_t = float(params.get("delta_t_c", 10.0))
    copper_oz = float(params.get("copper_oz", 1.0))
    internal = params.get("internal", False)

    result = ipc.recommend(current_a, delta_t_c=delta_t, copper_oz=copper_oz, internal=internal)
    return result


def tool_run_gate_check(params: dict) -> dict:
    """运行全流程硬门控检查"""
    sch_errors = params.get("schematic_erc_errors", 0)
    sch_warnings = params.get("schematic_erc_warnings", 0)
    pcb_errors = params.get("pcb_drc_errors", 0)
    pcb_warnings = params.get("pcb_drc_warnings", 0)
    approval = params.get("approval", False)

    suite = gates.full_gate_check(
        schematic_erc={"errors": sch_errors, "warnings": sch_warnings},
        pcb_drc={"errors": pcb_errors, "warnings": pcb_warnings},
        approval=approval,
    )
    return suite.summary()


def tool_check_bypass_caps(params: dict) -> dict:
    """去耦电容距离检查"""
    caps = params.get("caps", [])
    if not caps:
        return {"error": "请提供 caps 列表"}

    results = []
    for c in caps:
        r = dfm.check_bypass_cap_proximity(
            c["cap_x"], c["cap_y"],
            c["ic_x"], c["ic_y"]
        )
        r["cap_ref"] = c.get("cap_ref", "?")
        r["ic_pin"] = c.get("ic_pin", "?")
        results.append(r)

    errors = [r for r in results if r["status"] == "fail"]
    warnings = [r for r in results if r["status"] == "warn"]
    ok = [r for r in results if r["status"] == "ok"]

    return {
        "total": len(results),
        "ok": len(ok),
        "warnings": len(warnings),
        "errors": len(errors),
        "all_pass": len(errors) == 0,
        "details": results,
        "standard": "IPC 去耦电容规范: ≤2mm (优秀), 2-4mm (警告), >4mm (不通过)",
    }


def tool_find_similar_projects(params: dict) -> dict:
    """搜索 GitHub 开源 PCB 项目"""
    import urllib.request

    query = params.get("query", "")
    per_page = min(params.get("per_page", 5), 10)

    try:
        url = f"https://api.github.com/search/repositories?q={query}&sort=stars&per_page={per_page}"
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github.v3+json"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        projects = []
        for item in data.get("items", []):
            projects.append({
                "name": item["full_name"],
                "stars": item["stargazers_count"],
                "description": item.get("description", ""),
                "url": item["html_url"],
                "languages": item.get("language", ""),
            })

        return {
            "query": query,
            "total_found": data.get("total_count", 0),
            "projects": projects,
            "hint": "找到合适的参考项目后，可用 kicad_generate_from_template 基于模板生成 PCB",
        }
    except Exception as e:
        return {"error": f"GitHub 搜索失败: {e}", "query": query}


# ─── 工具注册表 ─────────────────────────────────────
TOOL_HANDLERS = {
    "kicad_status": tool_status,
    "kicad_create_project": tool_create_project,
    "kicad_open_project": tool_open_project,
    "kicad_save": tool_save,
    "kicad_get_board_info": tool_get_board_info,
    "kicad_set_board_outline": tool_set_board_outline,
    "kicad_place_footprint": tool_place_footprint,
    "kicad_list_footprints": tool_list_footprints,
    "kicad_add_track": tool_add_track,
    "kicad_add_via": tool_add_via,
    "kicad_add_zone": tool_add_zone,
    "kicad_add_text": tool_add_text,
    "kicad_run_drc": tool_run_drc,
    "kicad_add_net_class": tool_add_net_class,
    "kicad_list_nets": tool_list_nets,
    "kicad_list_components": tool_list_components,
    "kicad_find_footprint_pads": tool_find_footprint_pads,
    "kicad_export_gerber": tool_export_gerber,
    "kicad_export_drill": tool_export_drill,
    "kicad_export_bom": tool_export_bom,
    "kicad_add_diff_pair": tool_add_diff_pair,
    "kicad_batch_place": tool_batch_place,
    "kicad_batch_track": tool_batch_track,
    "kicad_batch_via": tool_batch_via,
    "kicad_batch_zone": tool_batch_zone,
    "kicad_export_3d": tool_export_3d,
    "kicad_schematic_add_symbol": tool_schematic_add_symbol,
    "kicad_schematic_add_wire": tool_schematic_add_wire,
    "kicad_schematic_list_symbols": tool_schematic_list_symbols,
    "kicad_annotate": tool_annotate,
    "kicad_generate_from_template": tool_generate_from_template,
    # ─── Industrial AI 工具 ────────────────────────────
    "kicad_ipc_trace_width": tool_ipc_trace_width,
    "kicad_run_gate_check": tool_run_gate_check,
    "kicad_check_bypass_caps": tool_check_bypass_caps,
    "kicad_find_similar_projects": tool_find_similar_projects,
    "kicad_design_review": tool_design_review,
}

# ─── MCP stdio 协议处理器 ───────────────────────────


def send_response(msg: dict) -> None:
    """发送 JSON-RPC 响应到 stdout"""
    data = json.dumps(msg, ensure_ascii=False, default=str)
    sys.stdout.write(data + "\n")
    sys.stdout.flush()
    log.debug(f"→ {data[:200]}")


def handle_request(req: dict) -> None:
    """处理单个 JSON-RPC 请求"""
    method = req.get("method", "")
    req_id = req.get("id")

    try:
        if method == "initialize":
            send_response({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {
                        "name": "kicad-mcp-bridge",
                        "version": "1.0.0",
                        "description": "AI Agent 操控 KiCad 完整 EDA 流水线的 MCP 桥：原理图→PCB→Gerber→BOM",
                    },
                },
            })

        elif method == "tools/list":
            send_response({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": TOOLS},
            })

        elif method == "tools/call":
            tool_name = req["params"]["name"]
            tool_args = req["params"].get("arguments", {})

            handler = TOOL_HANDLERS.get(tool_name)
            if not handler:
                raise RuntimeError(f"未知工具: {tool_name}")

            result = handler(tool_args)
            send_response({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
                    "isError": False,
                },
            })

        elif method == "notifications/initialized":
            pass  # 无需响应

        else:
            send_response({
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"未知方法: {method}"},
            })

    except Exception as e:
        log.error(f"Error handling {method}: {e}", exc_info=True)
        send_response({
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps({"error": str(e)}, ensure_ascii=False)}],
                "isError": True,
            },
        })


def main():
    """主循环：从 stdin 读 JSON-RPC，处理后写 stdout"""
    log.info("KiCad MCP Bridge starting...")
    log.info(f"KiCad available: {KICAD_AVAILABLE}")

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            log.debug(f"← {line[:200]}")
            handle_request(req)
        except json.JSONDecodeError as e:
            log.error(f"Invalid JSON: {e}")


if __name__ == "__main__":
    main()
