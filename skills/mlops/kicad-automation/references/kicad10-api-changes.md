# KiCad 10 API 变更对照表 (2026-07-23)

> 测试版本: KiCad 10.0.4 on Windows, Python pcbnew

## 封装 (Footprint)

| 操作 | KiCad ≤9 | KiCad 10 |
|------|----------|----------|
| 加载 | `FOOTPRINT(board)` + `SetFPID(LIB_ID)` | `FootprintLoad(.pretty路径, 封装名)` |
| 焊盘 | ❌ 空壳 (pad_count=0) | ✅ 完整焊盘 |
| 库名 | `LIB_ID("Resistor_SMD", "R_0805")` | `FootprintLoad(".../Resistor_SMD.pretty", "R_0805")` |

## 层 (Layer)

| 操作 | KiCad ≤9 | KiCad 10 |
|------|----------|----------|
| 查找层 | `range(GetCopperLayerCount())` → 漏 B.Cu | `_get_layer_id(board, name)`: range(60) |
| F.Cu | 索引 0 | 索引 0 |
| B.Cu | 索引 31 (可能) | 索引 2 |
| F.Mask | — | 索引 1 |

## DRC

| 操作 | KiCad ≤9 | KiCad 10 |
|------|----------|----------|
| 引擎 | `DRC_ENGINE().RunTests()` | **已移除** |
| 替代 | — | `kicad-cli pcb drc --output rpt` |

## Gerber

| 操作 | KiCad ≤9 | KiCad 10 |
|------|----------|----------|
| 高级属性 | `SetUseGerberAdvancedAttributes(True)` | **已移除** |

## 钻孔 (Drill)

| 操作 | KiCad ≤9 | KiCad 10 |
|------|----------|----------|
| SetOptions | `(mirror, header, x, y, merge)` 5参数 | `(mirror, header, VECTOR2I, merge)` 4参数 |

## 其他保留

| 操作 | 状态 |
|------|------|
| Export STEP/3D | 通过 `kicad-cli pcb export step`（`IO_MGR.STEP` 不稳定） |
| WriteDRCReport | 需要 KiCad GUI 上下文，headless 崩溃，**不可用** |

## 环境信息

```
KiCad Python: D:/sofeware/EDA/bin/python.exe
系统 Python: D:/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe
库根目录: D:/sofeware/EDA/share/kicad/footprints/
库表: ~/AppData/Roaming/kicad/10.0/fp-lib-table
pcbnew.py: D:/sofeware/EDA/bin/Lib/site-packages/pcbnew.py (~1MB, SWIG)
```
