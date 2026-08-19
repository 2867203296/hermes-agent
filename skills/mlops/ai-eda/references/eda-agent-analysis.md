# eda-agent 深度架构分析 (2026-08-15)

## 核心思路

"AI 直接操控 EDA GUI"，三层桥接：

```
MCP Client → eda-agent (Python, 全部智能) → File IPC → EDA Scripting Engine
```

不是给 AI 知识提示，是让 AI 像人一样在 EDA 界面里操作。

## 技术细节

### IPC 机制

文件对传 + ID 匹配：
- Python 写 `request_<id>.json` → Altium DelphiScript 读 → 写 `response_<id>.json` → Python 读
- keep-alive ping 每 30s，防止 10min auto-shutdown
- 活跃模式 10ms 轮询，空闲模式 100ms 轮询

### 工具分类 (Altium 后端 ~400 个)

| 类别 | 内容 |
|------|------|
| application | 应用控制、保存、导出 |
| project | 项目信息、网表、连通性 |
| library | 符号管理、参数填充、引脚批量添加 |
| generic | 四个泛型 primitive（obj_query/modify/create/delete）|
| pcb | PCB 对象查询/修改/创建、DRC、走线、元件移动 |
| design agent | DesignPlan 结构化执行流程 |

### 关键设计亮点

1. **Generic Primitives** — `obj_query`, `obj_modify`, `obj_create`, `obj_delete` 用 late-binding 工作，避免为每种对象类型写 handler。这是减少工具膨胀的关键模式。

2. **Batch Primitives** — `obj_batch_modify`, `pcb_place_tracks`, `pcb_move_components` 等把 N 次 LLM turn 压缩成 1 次 IPC 往返。

3. **Design Agent Surface** — 六个高阶工具组成闭环：get_discipline → validate_plan → execute_plan → audit_schematic → validate

4. **Canonical Circuit Blocks** — 12 种预定义电路模块（decoupling, pullup, voltage_divider, rc_lowpass, crystal, pi_filter, mosfet_high_side 等）。调用时提供部分名称，AI 自动处理连线模式。

5. **Motif Composer** — 三层次布局策略：(1) Sugiyama/力导向给出基线位置 (2) VF2 子图同构检测经典子电路，映射到冻结的规范布局 (3) 角色配对 nudges（如 decap 距 IC 400 mils）。碰撞修复 + 页面边界约束。

6. **Datasheet-first Discipline** — 每个组件输出携带 `_datasheet_guidance`；禁止 AI 编造 SPICE 模型文件；强制 WebFetch/WebSearch。

7. **Sch ↔ PCB Netlist Crossref** — `crossref_net(net_name)` 比较原理图引脚列表 vs PCB pad 列表，捕获 ECO drift 和过时布线。

8. **Offline Review** — `eda-agent review --offline <file>` 不打开 EDA 做组件审查，适合 CI/CD gate。

## 已知限制

- DelphiScript 引擎可能崩溃（Undeclared identifier / variant type error），恢复方式：Altium 脚本 IDE 按 Stop → 重启 StartMCPServer
- UNC 网络路径打开项目有问题（需 mapped drive）
- 非 Latin-1 字符变问号（DelphiScript 单字节字符串限制）
- ECO 同步不可靠脚本化（需要人工确认弹窗）
- ALTUIUM 自身脚本按钮在 server 运行时暂时不可用

## 与 kicad-mcp-bridge 对比参考

见上层 SKILL.md 中的完整对比表。

核心结论：**你的优势在于轻量+稳定+模板出片，不足在于批量操作和设计计划闭环缺失。**
