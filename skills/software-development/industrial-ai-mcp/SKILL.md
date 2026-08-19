---
name: industrial-ai-mcp
description: 工业AI与MCP桥接：AI Agent操控PLC/工控设备的架构模式、开源生态、西门子S7/TIA Portal集成方案
triggers:
  - 工业AI、PLC编程、工控自动化、西门子S7、TIA Portal
  - MCP桥接硬件设备、边缘AI Agent、TinyML
  - 嵌入式AI交叉领域、OT/IT融合
---

# 工业AI MCP桥接

## 概述

2025-2026年GitHub上工业AI爆发，核心模式：**MCP协议 → 工控设备API → 硬件操控**。西门子因为S7-1500/1200内置Webserver，最先被社区接上AI。

## 核心架构模式

```
AI Agent (Claude/Codex/Gemini)
    ↓ MCP 协议
MCP Bridge Server (TypeScript/C#/Python)
    ↓ 设备原生协议 (JSON-RPC / Modbus / OPC-UA / MQTT)
PLC / 工控硬件
```

两种桥接方式：
1. **运行时桥接**（s7-mcp-bridge）：操控正在运行的PLC，读写变量、处理报警
2. **工程桥接**（tia-portal-mcp）：操控TIA Portal工程文件，AI写PLC程序源码

## 关键技术项目

| 项目 | Stars | 栈 | 作用 |
|------|-------|-----|------|
| s7-mcp-bridge | 20⭐ | TypeScript + MCP Framework | 23个工具操控S7-1500/1200 PLC运行时 |
| tia-portal-mcp | 20⭐ | C# .NET 8 + .NET FW 4.8 | 10个工具操控TIA Portal V21工程 |
| NX_MCP | 30⭐ | Python | 47+工具操控西门子NX CAD |
| ForestHubAI edge-agents | 90⭐ | Rust | 30MB边缘AI Agent运行时 |

## 使用方法

### 为西门子PLC添加MCP桥接

```bash
# s7-mcp-bridge
git clone https://github.com/cadugrillo/s7-mcp-bridge.git
cd s7-mcp-bridge && npm install && npm run build
export PLC_IP_ADDRESSES="192.168.2.200,192.168.2.201"
npm run start
```

### 研究工业AI趋势

用GitHub API直搜（无需token，200OK），写文件再用Python解析：

```bash
curl -s "https://api.github.com/search/repositories?q=industrial+PLC+AI&sort=stars&order=desc&per_page=15" \
  -o result.json
python -c "import json; ..."  # 解析分析
```

搜索关键词模板：`industrial+PLC+AI`、`tinyML+edge`、`digital-twin+AI`、`manufacturing+LLM`、`siemens+AI`

## 西门子生态详情

详见 `references/siemens-ecosystem-2026.md`

## 注意事项

- S7 PLC webserver使用自签名证书，需跳过TLS验证
- TIA Portal Openness API必须.NET Framework 4.8，不能直接在.NET 8运行
- 工控设备写操作必须加安全确认（预览→审查→应用），不可直接写入
- 西门子DLL不随开源项目分发，需从本地TIA Portal安装目录加载
- 西门子官方已开源ix设计系统(356⭐)、ros-sharp(1190⭐)，拥抱开源态度明确
