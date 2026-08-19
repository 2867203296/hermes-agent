# Computer Use 项目完整目录 (2026-07-02)

> 从本日扫描中提取的项目数据，供 `agent-ecosystem-scanner` 使用。
> 关联知识库：`技术/Computer-Use生态全景.md`

## Computer Use 生态分层模型

```
应用层     — 用户直接用的桌面Agent
编排层     — 多模态Agent框架
浏览器层   — Web自动化引擎
接入层     — MCP桥接，Agent接入浏览器
感知层     — 屏幕理解、操作录制
```

## 万星俱乐部

| 项目 | 星 | 语言 | 定位 | GitHub |
|------|-----|------|------|--------|
| browser-use | 102k | Python | 领域王者，网站对Agent可访问 | browser-use/browser-use |
| UI-TARS-desktop | 37k | TS | 字节多模态Agent全栈 | bytedance/UI-TARS-desktop |
| OpenCLI | 25k | JS | 任何网站变CLI | jackwener/OpenCLI |
| OmniParser | 25k | 微软 | 纯视觉GUI屏幕解析 | microsoft/OmniParser |
| opcode | 22k | TS | Claude Code GUI套件 | winfunc/opcode |
| cua | 19k | - | Computer Use开源基础设施 | trycua/cua |
| nanobrowser | 13k | TS | OpenAI Operator替代 | nanobrowser/nanobrowser |
| mcp-chrome | 12k | TS | Chrome MCP Server | hangwin/mcp-chrome |
| Agent-S | 12k | Python | 像人一样用电脑 | simular-ai/Agent-S |
| bytebot | 11k | TS | 自托管AI桌面Agent | bytebot-ai/bytebot |

## MCP桥接层（可直连Hermes）

| 项目 | 星 | 语言 | 定位 |
|------|-----|------|------|
| mcp-chrome | 12k | TS | Chrome扩展MCP，真实浏览器 |
| BrowserWing | 1.3k | Go | 浏览器操作转MCP |
| stealth-browser-mcp | 1.3k | Python | 反爬虫MCP |
| OpenTabs | 834 | TS | API调用替代DOM点击 |

## 桌面Agent（Windows原生）

| 项目 | 星 | 语言 | 定位 |
|------|-----|------|------|
| LobsterAI | 5.4k | TS | 网易，基于OpenClaw |
| skales | 1.1k | TS | 全平台个人桌面Agent |

## 编码Agent

| 项目 | 星 | 语言 | 定位 |
|------|-----|------|------|
| fanbox | 858 | JS | Vibe coding驾驶舱 |
| Godcoder | 270 | Rust | 本地优先编码Agent |
| foreman | 182 | Python | 多Agent编排TUI |
| Forge | 24 | TS | Claude驱动AI软件工程师 |

## 新兴方向

| 项目 | 星 | 语言 | 定位 |
|------|-----|------|------|
| BrowserSkill | 73 | Rust | 腾讯，Agent用真实浏览器 |
| open-record-replay | 121 | - | Mac操作录制回放 |
| iphone-use | 14 | Rust | Computer Use扩展到iPhone |

## Hermes 接入决策矩阵

| 场景 | 方案 | 安装复杂度 | 优先级 |
|------|------|-----------|--------|
| 桌面GUI操控 | cua-driver（Hermes内置） | `hermes computer-use install` | 已内置 |
| 真实浏览器操控 | mcp-chrome（MCP接入） | Chrome扩展 + npm bridge | P0 |
| 批量网页自动化 | browser-use（Python SDK） | pip install | P0 |
| 纯视觉屏幕理解 | OmniParser（微软） | 待评估 | P1 |
| 架构参考 | LobsterAI（OpenClaw同源） | 分析学习 | P2 |
