# KiCad 10.0.4 pcbnew API 参考 (2026-07-23 实测)

## 环境
- KiCad 10.0.4 @ D:/sofeware/EDA/
- Python: D:/sofeware/EDA/bin/python.exe
- pcbnew 版本: 10.0.4

## 关键 API

### 封装加载 (正确方法)

```python
import pcbnew

# FootprintLoad(libname, name, preserveUUID=False)
# libname 必须是 .pretty 目录路径，不是别名
fp = pcbnew.FootprintLoad(
    'D:/sofeware/EDA/share/kicad/footprints/Resistor_SMD.pretty',
    'R_0805_2012Metric'
)
fp.GetPadCount()  # → 2

# 遍历焊盘
for pad in fp.Pads():
    print(f"Pad {pad.GetNumber()}: ({pad.GetPosition().x}, {pad.GetPosition().y})")
```

### 封装加载 (错误方法 — 无焊盘)

```python
# 这个方法创建的 FOOTPRINT 没有 pads
module = pcbnew.FOOTPRINT(board)
module.SetFPID(pcbnew.LIB_ID("Resistor_SMD", "R_0805_2012Metric"))
# GetPadCount() == 0  ← 空壳
```

### 库表解析

```python
# fp-lib-table 格式 (sexpr)
# (fp_lib_table
#   (lib (name "Resistor_SMD") (type "KiCad")
#        (uri "${KICAD10_FOOTPRINT_DIR}/Resistor_SMD.pretty") ...))

import re
table_path = os.path.expanduser("~/AppData/Roaming/kicad/10.0/fp-lib-table")
content = open(table_path).read()
for m in re.finditer(r'\(lib\s+\(name\s+"([^"]+)"\)[^)]*\(uri\s+"([^"]+)"\)', content):
    name, uri = m.group(1), m.group(2)
    uri = uri.replace("${KICAD10_FOOTPRINT_DIR}", "D:/sofeware/EDA/share/kicad/footprints")
    # → {"Resistor_SMD": "D:/sofeware/EDA/.../Resistor_SMD.pretty", ...}
```

### GetPluginForPath

```python
plug = pcbnew.GetPluginForPath("path/to/SomeLib.pretty")  # → PCB_IO 实例
plug = pcbnew.GetPluginForPath("path/to/")                 # → None
```

必须是精确的 `.pretty` 目录路径。

### Board 的 footprint 相关方法

```
DeleteAllFootprints, DetachAllFootprints, FindFootprintByPath,
FindFootprintByReference, Footprints, GetFirstFootprint, GetFootprint,
GetFootprints, GetParentFootprint
```

### FOOTPRINT 的 pad 相关方法

```
GetPadCount, GetPads, GetPad, FindPadByNumber, Pads,
CheckPads, FixUpPadsForBoard, GetFpPadsLocalBbox
```

## 文件路径速查

| 用途 | 路径 |
|------|------|
| KiCad Python | D:/sofeware/EDA/bin/python.exe |
| 封装库根 | D:/sofeware/EDA/share/kicad/footprints/ |
| 用户库表 | ~/AppData/Roaming/kicad/10.0/fp-lib-table |
| 系统库表 | D:/sofeware/EDA/share/kicad/template/fp-lib-table |
| server.py | D:/Hermes/kicad-mcp-bridge/server.py |
