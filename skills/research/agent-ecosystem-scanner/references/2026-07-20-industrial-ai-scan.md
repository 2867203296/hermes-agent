# 2026-07-20 工业 AI / 嵌入式 AI 生态全景扫描

> 扫描触发：用户观察到 GitHub 开始转向工业 AI，特别是西门子相关项目。
> 方法：GitHub Search API 多维查询 + 西门子组织仓库遍历。

## 核心发现：MCP 协议成为 AI 进入工控世界的标准桥接层

工业 AI 的落地路径已经清晰：自然语言 → MCP 桥接 → 工业协议（S7/Modbus/OPC-UA）→ PLC/SCADA/NX。

---

## 一、AI Agent 直连 PLC 控制器（最热方向）

### 西门子生态

| 项目 | Stars | 语言 | 功能 |
|------|-------|------|------|
| NX_MCP (DreamEnding) | 30⭐ | Python | 47+ MCP 工具让 AI Agent 操控西门子 NX (UG) GUI |
| s7-mcp-bridge (cadugrillo) | 20⭐ | Python | MCP Server → S7-1500/S7-1200 PLC 直连 |
| tia-portal-mcp (Czarnak) | 20⭐ | ? | LLM 直连 TIA Portal V21，AI 写 PLC 程序 |
| nxopen-mcp (mingfeng6684) | 新 | Python | AI Agent 获取 NXOpen .NET API，BGE-M3 + sqlite-vec 混合检索 |
| FaultMind (Bekirsg) | 新 | ? | AI Copilot 自动 PLC/SCADA 根因分析，Agentic RAG |
| AUCAD (LOGQS) | 新 | ? | 文字/图片 → Siemens NX 3D 模型 |
| tia-portal-code-agent (allanmarum) | 新 | ? | TIA Portal V21 Add-In + MCP AI Agent 集成 |
| SiemensOpcenterAgent (mustafaeminyesil) | 新 | ? | Siemens Opcenter AI Agent |
| OT-Hunter (adeiarias) | 新 | Python | LangGraph AI Agent 检测 OT 协议安全风险（Modbus 等） |

### 西门子官方开源项目（非 AI 但相关）

| 项目 | Stars | 说明 |
|------|-------|------|
| ros-sharp | 1190⭐ | C# ROS 通信库，工业机器人 |
| ix (Industrial Experience) | 356⭐ | 设计系统，Web 组件库 |
| jailhouse | 1946⭐ | Linux 分区 hypervisor，工业实时 |
| kas | 588⭐ | BitBake 项目配置工具（嵌入式 Linux） |
| industrialbenchmark | 147⭐ | Java 工业基准测试 |
| dtasm | 47⭐ | Rust 数字孪生装配，WebAssembly 沙箱 |
| powergym | 115⭐ | Gym 环境，配电系统 Volt-Var 控制 |
| meta-iot2050 | 161⭐ | SIMATIC IOT2050 Debian BSP |
| production-stack | 新 | vLLM 单实例→分布式无缝扩展 |

---

## 二、边缘 AI / TinyML 大爆发

| 项目 | Stars | 亮点 |
|------|-------|------|
| Z80AI | 1110⭐ | 2-bit 量化 LLM 跑在 1976 年 8 位 Z80 处理器上 |
| NVIDIA TensorRT-Edge-LLM | 481⭐ | 高性能 C++ 边缘 LLM/VLM 推理，面向 Physical AI |
| atome-lm (TilelliLab) | 140⭐ | 三元量化、零堆、$2 Cortex-M3，bit-exact Python↔C99↔QEMU |
| ForestHubAI/edge-agents | 90⭐ | 30MB 边缘 AI Agent 运行时，GPIO/UART/MQTT 一等公民 |
| edge-lm (TheStageAI) | 96⭐ | Tiny LLMs optimized for edge deployment |
| oneclaw (nclamvn) | 64⭐ | Rust AI Agent Kernel for Edge/IoT，5 层 + 6 LLM 提供商 |
| offgrid-llm | 53⭐ | 离线环境 LLM 编排器 |
| e2e_voice (muggle-stack) | 51⭐ | C++ 语音交互框架，ONNXRuntime + LLaMA.cpp，AEC/VAD/ASR/TTS/LLM/MCP |
| edgeai-nrf | 2⭐ | nRF5340 + nRF7002 工业电机振动异常检测，TinyML + Edge Impulse |

---

## 三、工业大模型评估与框架

| 项目 | Stars | 说明 |
|------|-------|------|
| IndustryBench (阿里) | 155⭐ | 多语言工业领域 LLM 评估基准 |
| ConstraintLLM | 208⭐ | 工业级约束编程 + LLM 神经符号框架 |
| ICRTL-Benchmark | 26⭐ | 工业 RTL 设计 LLM 评估（PPA + 代码生成） |
| IMR-LLM (ICRA 2026) | 19⭐ | 工业多机器人任务规划 + LLM 程序生成 |
| AI-PLC (miyatti777) | 44⭐ | 4 阶段 AI 产品生命周期管道 |
| GBQA (camel-ai) | 13⭐ | 工业级质量保证 Agent 评估基准 |

---

## 四、数字孪生 + AI

| 项目 | Stars | 说明 |
|------|-------|------|
| NVIDIA Omniverse AI Factories | 80⭐ | OpenUSD 数字孪生优化 AI 工厂 |
| Siemens dtasm | 47⭐ | Rust 数字孪生装配，WASM 沙箱 |
| Factory-Intelligence-Platform | 3⭐ | 开源工厂智能：质量漂移 + 合成仿真 + AI 工作流 |
| factory-takt-simulator | 3⭐ | 产线节拍模拟器 + PLC/MES 网关 + AI 分析 |
| NeuroSense AI | 4⭐ | 脑机接口认知数字孪生，工业安全 |
| adaptiv-x | 3⭐ | AAS + Eclipse BaSyx + FMI/FMU 自愈数字孪生 |

---

## 五、对郑鑫的价值分析

### 技能栈卡位

```
Python + AI Agent ───→ MCP 桥接工控（s7-mcp-bridge 就是 Python 写的）
嵌入式背景 ───→ TinyML / 边缘推理（纯软件的人不懂硬件，护城河）
逆向 API ───→ 工业协议（Modbus/S7/OPC-UA 也是协议，原理相通）
```

### 赛道时机

- 大厂刚开始投（西门子 GitHub 开源态度明确）
- 开源社区刚开始建（所有项目 stars < 100，蓝海）
- 不卷也不荒（既不是红海，也不是无人区）

### 可复制的路径

1. 学 s7-mcp-bridge 源码 → 理解 MCP + 工业协议桥接模式
2. 用 TIA Portal MCP 实操 → 体验 AI 写 PLC 程序
3. 关注 NVIDIA TensorRT-Edge-LLM → 边缘推理工程实践
4. 追踪 IndustryBench → 工业 LLM 评估标准

---

## 搜索参数记录

```bash
# 查询 1：工业 AI + 嵌入式 + 边缘
q=industrial+AI+edge+embedded+created:>2026-01-01&sort=stars&order=desc

# 查询 2：TinyML + 边缘 LLM + 工业 LLM + PLC AI
q=tinyML+OR+edge-llm+OR+industrial-llm+OR+plc-AI+created:>2025-07-01&sort=stars

# 查询 3：工业 Copilot + 工厂 AI + 制造 LLM
q=industrial+copilot+OR+factory+AI+OR+manufacturing+LLM+created:>2025-07-01&sort=stars

# 查询 4：西门子 AI + 数字孪生 + PLC AI Agent
q=siemens+AI+OR+digital-twin+industrial+OR+PLC+AI+agent+created:>2025-01-01&sort=stars

# 查询 5：数字孪生 + 工业 AI
q=digital-twin+industrial+AI+created:>2025-07-01&sort=stars

# 查询 6：西门子组织仓库
org:siemens repos?sort=updated&per_page=30
```
