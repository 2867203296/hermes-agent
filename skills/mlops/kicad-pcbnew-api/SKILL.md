---
name: kicad-pcbnew-api
description: KiCad 10 pcbnew Python API 踩坑记录：封装加载、库路径解析、MCP 热重载等关键问题
triggers:
  - kicad 元件无焊盘 / pad_count=0
  - kicad FootprintLoad / FOOTPRINT 封装加载
  - kicad 库路径 / fp-lib-table 解析
  - kicad MCP server 修改不生效
  - pcbnew API 用法 / KiCad Python API
---
# KiCad pcbnew API 踩坑

## 坑1: FOOTPRINT + SetFPID 不加载焊盘

**症状**: `kicad_find_footprint_pads` 返回 `pad_count: 0`，所有放置的元件无焊盘。

**根因**: 
```python
# ❌ 只设置 FPID，不加载焊盘数据
module = pcbnew.FOOTPRINT(board)
module.SetFPID(pcbnew.LIB_ID("Resistor_SMD", "R_0805_2012Metric"))
board.Add(module)
# → module.GetPadCount() == 0  ← 空壳！
```

**修复 (2026-07-23)**:
```python
# ✅ 从 .pretty 库路径加载完整封装
lib_path = "D:/sofeware/EDA/share/kicad/footprints/Resistor_SMD.pretty"
module = pcbnew.FootprintLoad(lib_path, "R_0805_2012Metric")
module.SetReference("R1")
board.Add(module)
# → module.GetPadCount() == 2  ← 正常！
```

影响到 `tool_place_footprint` 和 `tool_batch_place` 两个函数。

## 坑2: FootprintLoad 需要 .pretty 路径

`FootprintLoad(libname, name)` 的 `libname` 必须是 `.pretty` 目录的文件系统路径，不是库别名。内部调用 `GetPluginForPath(libname)` 找对应插件，路径不精确到 `.pretty` 返回 None。

库别名 → 路径映射方法：
1. 读用户级 `fp-lib-table`（`~/AppData/Roaming/kicad/10.0/`）
2. 正则匹配 `(lib (name "xxx") ... (uri "yyy.pretty") ...)`
3. 替换 `${KICAD10_FOOTPRINT_DIR}` 变量
4. 回退：拼接常见根路径 + 别名 + `.pretty`

已实现在 server.py 的 `_search_fp_lib_table()` 和 `_resolve_library_path()` 中。

## 坑3: server.py 修改后不生效

MCP server 进程是持久运行的。编辑 `server.py` 后，旧代码仍在内存中。

修复：Hermes 里执行 `/mcp reload` 重启子进程。

## 参考

- kicad-mcp-bridge 技能（完整 27 工具文档）
- `D:/Hermes/kicad-mcp-bridge/server.py`（实现代码）
