---
name: sdl-mcp-context-budget
description: SDL-MCP 符号增量账本：MCP 原生的上下文预算层，用符号卡片+光圈梯子实现 4-20 倍 token 节省。比 SigMap 更进一步，集成了实时索引、依赖图切片、策略门控。
triggers:
  - token 预算 / 上下文预算
  - 代码上下文压缩
  - MCP 代码智能工具
  - 依赖图分析
  - 代码变更影响范围
  - 编码 Agent token 优化
---

# SDL-MCP 符号增量账本

## 一句话

**SDL-MCP = SigMap 升级版 + MCP 原生 + 依赖图 + 策略门控。** 给 AI 编码 Agent 装一个"上下文光圈"，从窥孔到全开逐级放行，大多数问题在窥孔级别就解决了。

## 核心架构：三件套

### 1. Symbol Cards（符号卡片）
每个函数/类/接口/变量变成一张 ~100 token 的卡片，包含签名、类型、依赖边、社区归属、调用链角色。一张卡片替代 2000 token 的源文件。

### 2. Iris Gate Ladder（光圈梯子）
四档光圈控制上下文流量：

| 档位 | 场景 | 消耗 | 节省倍数 |
|------|------|------|----------|
| Rung 1: 符号卡片 | "parseConfig 接受什么参数？" | ~100 tok | 20x |
| Rung 2: 依赖切片 | "AuthService 的结构是什么？" | ~300 tok | 13x |
| Rung 3: 调用链追踪 | "this.cache 在哪被赋值？" | ~500 tok | 4x |
| Rung 4: 原始代码 | 需要完整实现体时 | 需说明理由才放行 | 无 |

关键设计：**绝大多数问题在 Rung 1-2 就解决了，根本不需要读原始代码。**

### 3. Graph Slicing（依赖图切片）
不按目录结构读文件，而是沿着依赖图遍历。调用边权重 1.0、配置边 0.8、导入边 0.6，在 token 预算内返回最相关符号。支持自然语言任务描述自动发现入口符号。

## 超出 SigMap 的能力

| 特性 | SigMap | SDL-MCP |
|------|--------|---------|
| 原理 | TF-IDF 签名匹配 | 符号图谱 + 加权依赖遍历 |
| 输出粒度 | 文件级别排名 | 函数/类级别符号卡片 |
| 增量更新 | 全量重建 | 实时索引，未保存代码也可见 |
| 变更分析 | 无 | git diff → 语义影响范围 + PR 风险评分 |
| 访问控制 | 无 | Rung 4 策略门控，需说明理由 |
| Agent 反馈 | 静态 | 反馈循环，标记有用/缺失符号 |
| MCP 集成 | 有 | 原生 MCP server，sdl-mcp serve --stdio |

## 安装条件

- **Node.js 24+**（硬性要求，用了新特性）
- `npm install -g sdl-mcp --legacy-peer-deps`
- `sdl-mcp init -y --auto-index`（初始化 + 索引）
- `sdl-mcp serve --stdio`（启动 MCP server）

## 对 Hermes 的价值

### P0 直接接入
配到 config.yaml：
```yaml
mcp_servers:
  sdl:
    command: "sdl-mcp"
    args:
      - "serve"
      - "--stdio"
```
Hermes 获得 15+ 工具：sdl.context、sdl.symbol.get、sdl.slice.build、sdl.delta.analyze、sdl.pr.risk.analyze 等。

### 可借鉴的设计
1. **光圈梯子思路**：Hermes 读文件时加预算控制——先读签名（~100 tok），不够再读关键段（~500 tok），还不够才读全文。不需要 Node.js 依赖
2. **任务感知上下文**：sdl.context 按 debug/review/implement/explain 四种任务类型选不同检索策略。Hermes 的工具选择也可以加任务类型参数
3. **反馈闭环**：sdl.agent.feedback 标记哪些符号有用哪些缺失。Hermes 可以记录文件命中率，自动调整搜索策略
4. **实时索引**：文件变更自动更新符号卡片。Hermes 的 knowledge-base 可以借鉴，不用手动重建

## 与 SigMap 的分工

- **SigMap 适合**：快速评估项目、一次性代码理解、不需要 Node.js 的轻量场景
- **SDL-MCP 适合**：持续开发中的日常使用、需要依赖分析/变更影响分析、MCP 原生集成

两者不冲突，可以共存。SigMap 做快速索引，SDL-MCP 做深度分析。

## 参考

- GitHub：https://github.com/GlitterKill/sdl-mcp
- 安装：`npm install -g sdl-mcp --legacy-peer-deps`（需要 Node.js 24+）
