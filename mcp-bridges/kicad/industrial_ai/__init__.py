#!/usr/bin/env python3
"""
Industrial AI 模块 — 从 GitHub 开源项目学到的工程精华

来源:
    pcbflow (NijoP, MIT) — IPC-2221 线宽求解 + 硬门控
    OpenPCB (yuanmk26) — 分阶段 schema-first 设计
    kicad-ai-assistant (toandeptrai16zz) — AI DRC 去耦电容检查

模块:
    ipc.py   — IPC-2221 / IPC-2152 线宽 & 过孔电流计算
    dfm.py   — DFM/DRC 制造可行性检查
    gates.py — 硬门控系统 (全 PASS + 人工审批 → 才出 Gerber)
"""

from . import ipc
from . import dfm
from . import gates

__all__ = ["ipc", "dfm", "gates"]
