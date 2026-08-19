# 设计验证闭环架构

## 调用链

```
kicad_generate_from_template(template)
  ├── create_project → board_outline → batch_place → route
  ├── zones → net_classes → save
  ├── export_gerber / export_drill / export_bom
  ├── run_drc
  └── closed_loop_verify(template)   ← 第11步，新增
        ├── 加载模板 JSON
        ├── generate_spice_netlist(components, connections)
        ├── dc_operating_point(netlist)
        │     └── 节点电压法 + 高斯消元
        ├── _ipc_recommend(current_a) → 对比 net_classes 线宽
        ├── _check_bypass_caps(components, connections)
        │     └── ≤2mm OK / 2-4mm WARN / >4mm FAIL → 修复坐标
        └── 返回 {issues[], fixes[], fix_commands[]}
```

## 文件位置

- 闭环引擎: `D:/Hermes/industrial-protocols-bridge/closed_loop.py`
- 集成点: `D:/Hermes/kicad-mcp-bridge/server.py` 第1458行
- MCP工具: `design_verify`

## 故障模式

- 导入失败（MCP未重启） → `warnings=["闭环验证失败: ..."]`，面板仍可正常出
- DC分析失败（电路开路） → `gate_status=FAIL, type=POWER_OPEN`
- IPC线宽不足 → 自动生成 `adjust_trace_width` 修复命令
- 去耦电容太远 → 自动生成 `move_cap` 修复坐标

## 修复命令格式

```json
{
  "fixes": [
    {"action": "adjust_trace_width", "net": "VCC", "from": 0.25, "to": 0.86},
    {"action": "move_cap", "cap": "C3", "to_x": 27, "to_y": 29}
  ],
  "fix_commands": [
    "kicad_add_net_class name=VCC track_width=0.86",
    "kicad_place_footprint reference=C3 x=27 y=29"
  ]
}
```
