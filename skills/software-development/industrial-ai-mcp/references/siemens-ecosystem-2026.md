# 西门子工业AI开源生态 (2026年7月)

## 核心项目架构分析

### 1. s7-mcp-bridge — AI操控运行中的PLC

**仓库**: cadugrillo/s7-mcp-bridge (MIT, TypeScript)

**数据流**:
```
AI Agent → MCP HTTP-Stream → TypeScript Server → HTTPS POST 192.168.x.x/api/jsonrpc → S7 PLC Webserver → CPU
```

**通信细节**:
- 协议: JSON-RPC 2.0 over HTTPS
- 认证: X-Auth-Token header（先调ApiLogin获取）
- 超时: 5秒（AbortSignal.timeout）
- TLS: 跳过自签名证书验证（工业网络无公网CA）
- 23个MCP Tool覆盖: 读写变量、浏览标签树、报警管理、诊断缓冲区、CPU模式切换、系统时钟、备份

**关键实现** (src/utils/Fetch.ts, 仅40行):
```typescript
const response = await fetch(`https://${plcIpAddress}/api/jsonrpc`, {
    method: "POST",
    headers: { "X-Auth-Token": authInfos.token },
    body: JSON.stringify(method),
    signal: AbortSignal.timeout(5000),
});
```

**读写示例**:
- 读: `PlcProgram.Read(var="MotorSpeed")` → 返回当前值
- 写: `PlcProgram.Write(var="CoolingPump", value=true)` → 启动冷却泵
- 浏览: `PlcProgram.Browse(mode="children", type=["data_blocks","tags"])` → 列出所有数据块和标签
- 报警: `Alarms.Browse(language="en-US", count=50)` → 读取活跃报警
- 诊断: `DiagnosticBuffer.Browse(count=0)` → 获取诊断缓冲区状态

### 2. tia-portal-mcp — AI写PLC程序源码

**仓库**: Czarnak/tia-portal-mcp (MIT, C#)

**双进程架构**（核心技术难点）:
```
TiaMcpServer (.NET 8, stdio MCP Host)
    ↓ stdin/stdout JSON NDJSON
OpennessWorker (.NET Framework 4.8)
    ↓ Siemens.Engineering.* DLL (本地安装)
TIA Portal V21 实例
    ↓
.ap21 工程项目
```

- 必须双进程：Siemens Openness API 用了 .NET Remoting，不可能在 .NET 8 跑
- Worker 持久化：进程生命周期内只 Attach TIA Portal 一次，避免反复弹权限对话框
- NDJSON 管道：每行一个 JSON 请求/响应，stderr 被重定向捕获为结构化警告

**写安全机制**（Preview-Then-Apply）:
1. `preview_write_batch(operations)` → 返回 safetyToken + currentStateHash
2. AI 审查预览结果
3. `apply_write_batch(operations, confirm=true, safetyToken)` → 校验后执行
4. Token 一次性使用，10分钟过期，绑定到操作列表+项目状态的哈希
5. 执行失败第一条就停，不回滚
6. 审计日志写入 `%LOCALAPPDATA%\TiaMcpServer\audit\`

**BlockExporter/BlockImporter** (核心价值):
- 导出: `Block.Export(FileInfo, ExportOptions.None)` → Simatic ML XML (FLgNet格式)
- 导出: `Block.ExportAsDocuments(DirectoryInfo)` → s7dcl文档包（人类可读梯形图文本）
- 导入: `Blocks.Import(FileInfo, ImportOptions.Override)` → 写回修改
- 创建: 动态生成 Simatic ML XML → 临时文件 → Import → 删除临时文件
- 非确定性去除: StripNonDeterministic() 删除 DocumentInfo/Created 时间戳，保证幂等

**10个操作能力**:
- 读: browse_project_tree, get_block_content, list_tag_tables, read_hardware_config, read_cross_references, search_equipment_catalog, compile_check
- 写: update_block_logic, create/delete_block, create/delete_tag, add_network_device, configure_network_device, start/stop_plc
- 项目: open/create/save/archive/close_project
- 批处理: execute_read_batch (最多50条), preview_write_batch/apply_write_batch

### 3. NX_MCP — AI操控西门子NX CAD

**仓库**: DreamEnding/NX_MCP (30⭐, Python)

47+ MCP工具操控西门子NX (UG)，让AI Agent直接操作CAD软件创建/修改3D模型。

### 4. FaultMind — AI工业Copilot

**仓库**: Bekirsg/FaultMind (新项目)

Agentic RAG自动做PLC/SCADA根因分析，面向自主运维场景。

## 其他值得关注的工业AI项目

- **阿里 IndustryBench** (155⭐): 多语言工业领域LLM评估基准
- **ConstraintLLM** (208⭐): 神经符号框架，工业级约束编程
- **Z80AI** (1110⭐): 2-bit量化LLM跑在1976年的8位Z80芯片上
- **atome-lm** (140⭐): 三元量化，跑在$2 Cortex-M3单片机
- **NVIDIA TensorRT-Edge-LLM** (481⭐): 高性能C++边缘LLM推理
- **AI-PLC** (44⭐): 4阶段AI产品生命周期流水线

## 职业机会分析

工业AI交叉领域现状：
- 需求端：工控行业极度缺AI人才，工厂数字化浪潮
- 供给端：纯AI人才不懂PLC/工控，工控工程师不懂AI
- 桥梁价值：MCP协议成为AI进入工控世界的标准接口
- 可复制性：不仅是西门子，三菱/欧姆龙/倍福/贝加莱都可相同模式

技术栈交集（郑鑫的护城河）：
- Python + AI Agent → MCP桥接工控设备
- 嵌入式背景 → TinyML/边缘推理（纯软件的人不懂硬件）
- 逆向API经验 → 工控协议（Modbus/S7/OPC-UA）也是协议，原理相通
