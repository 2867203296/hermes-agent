---
name: kicad-automation
description: KiCad EDA 自动化操作：MCP bridge 调试、KiCad 10 API 兼容性、全链路排障。与 kicad-mcp-bridge 技能互补（那是用户写的参考文档，这是操作手册）。
triggers:
  - KiCad 操作失败 / 出错 / 排查
  - kicad_ 工具无响应或返回空
  - PCB 焊盘为 0 / pad_count: 0
  - B.Cu 层找不到
  - DRC 报错 AttributeError
  - KiCad 10 API 变更
  - MCP server 代码改了但不生效
  - Gerber/钻孔导出报错
---

# KiCad 自动化操作手册

与 `kicad-mcp-bridge` 互补——那是架构参考，这是实操排障。

## MCP Server 代码修改不生效

**根因**：Hermes 的 MCP stdio 连接是持久化子进程。修改 `server.py` 后不会自动重新加载。

```bash
# 杀旧进程
powershell -Command "Get-CimInstance Win32_Process -Filter 'name=\"python.exe\"' | Where-Object { $_.CommandLine -like \"*server.py*\" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
```

下次调用任何 kicad 工具时 Hermes 自动重连。

## KiCad 10 API 兼容性速查

### 封装加载：空壳 vs 真焊盘

```python
# ❌ 焊盘永远是 0
module = pcbnew.FOOTPRINT(board)
module.SetFPID(LIB_ID("Resistor_SMD", "R_0805_2012Metric"))

# ✅ 从库文件加载
lib_path = "D:/sofeware/EDA/share/kicad/footprints/Resistor_SMD.pretty"
module = pcbnew.FootprintLoad(lib_path, "R_0805_2012Metric")
```

### 库别名的路径解析

`FootprintLoad` 第一个参数必须是 `.pretty` 目录的完整路径。解析方法：读 `fp-lib-table` 文件 sexpr 格式 → `{别名: 路径}`。

### 层 ID 查找

`GetCopperLayerCount()` 返回 2 但只覆盖 F.Cu(0) 和 F.Mask(1)，B.Cu 在索引 2。扫描 0-59：

```python
def _get_layer_id(board, layer_str):
    for i in range(60):
        if board.GetLayerName(i) == layer_str:
            return i
```

### DRC

KiCad 10 移除了 `DRC_ENGINE`，用 `kicad-cli pcb drc` 命令。

### Gerber

移除 `SetUseGerberAdvancedAttributes` 调用。

### 钻孔

`SetOptions` 参数从 6 变 4，offset 合并为 `VECTOR2I(0, 0)`。

## 故障诊断流程

1. `kicad_find_footprint_pads` 返回 `pad_count: 0`
   → 检查 `server.py` 是否用 `FootprintLoad` 而非 `FOOTPRINT(board)`
   → 检查 MCP 进程是否已重启

2. add_zone 报"未找到层: B.Cu"
   → 检查层查找是否扫描了索引 2 以上

3. DRC 报 `AttributeError: DRC_ENGINE`
   → KiCad 10 已移除，改用 kicad-cli

4. BOM 返回 `total_parts: 0`
   → 封装是用旧代码创建的（空壳），重建项目

## 全链路验证清单

创建→板框→放置→焊盘→布线→敷铜→DRC→Gerber→钻孔→BOM

每个环节的关键验证：
- batch_place: `errors: null`
- find_footprint_pads: `pad_count > 0`
- add_zone: B.Cu 不报错
- DRC: kicad-cli 跑通
- BOM: `total_parts > 0`
