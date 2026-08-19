---
name: hermes-context-optimization
description: Hermes 上下文优化全方案：借鉴 Continuous-Claude 的抗压缩架构、OpenClaw 优化指南的 harness 理论、上下文预算分层策略。解决会话越长越蠢的问题。
triggers:
  - 上下文优化 / context 优化
  - 会话变慢 / token 爆炸
  - 记忆管理 / compaction
  - Hermes 性能调优
  - 长期会话退化
---

# Hermes 上下文优化全方案

## 问题

AI Agent 会话越长越蠢——上下文塞满了就 compaction（压缩），一压缩就丢细节，丢了细节就开始犯错。这是所有 Agent 的通病，不管是 Claude Code 还是 Hermes。

## 借鉴一：Continuous-Claude（3.8k⭐）

### 核心口号：Compound, don't compact.

**不要压缩上下文，要自动提取知识再重新开始。**

传统做法是 compaction：上下文满了就压缩，丢细节。
Continuous-Claude 的做法是：每个会话结束时自动提取关键知识存到记忆系统，然后新会话带着完整知识库重新开始，而不是带着一坨压缩过的屎山继续。

### YAML 交接（Handoff）

比自然语言交接省 token。不是"上次我们讨论了认证流程，改了三处..."，而是结构化数据：

```yaml
session_47:
  task: "fix login bug"
  decisions:
    - moved token validation to middleware
    - deprecated old JWT lib
  files_touched: [auth/middleware.ts, auth/token.ts]
  open_issues: ["rate limit not tested"]
```

### TLDR 代码分析（5 层）

不读整个文件，而是分层：
1. 文件签名（导出函数名、类名）— 10-20 token
2. 函数签名（参数+返回类型）— 50-100 token
3. 关键逻辑摘要 — 200 token
4. 依赖关系 — 100 token
5. 完整源码 — 2,000+ token

大多数问题在 1-2 层就解决了。

### 记忆守护进程

后台自动从会话中提取可复用的知识，不等用户手动总结。每次 compact 之前先 extract，保证不丢东西。

## 借鉴二：OpenClaw 优化指南（361⭐）

### Harness 理论

**Agent 的能力 80% 来自 harness（马具），不是模型本身。**

```
模型权重 ← 你改不了
Harness（你可控的）：
  ├─ 指令（SOUL/AGENTS/MEMORY/skills）
  ├─ 上下文工程（预算 + 渐进式披露）
  ├─ 工具 + 审批（语义分类）
  ├─ 护栏（hooks、验证循环）
  ├─ 记忆层（memory-core + 检索）
  └─ 编排（5 种协调模式）
         ↓
    生产效果
```

### 已验证的关键优化（OpenClaw 2026.6.11）

| 优化 | 效果 | Hermes 对应 |
|------|------|-----------|
| 自动快速模式 | 短对话走快速通道，长对话自动切回 | Hermes 的 model fallback |
| prompt-cache 保留 | 工具密集会话保留缓存 | 国内模型也可以用 |
| 故障转移 | provider 过载自动切备用 | config.yaml 多 provider |
| 按 Agent 计费 | 每个 agent 单独看花费 | cron job 监控 |
| 通道自恢复 | 消息队列卡死自动复活 | cron job 心跳 |

## Hermes 落地方案

### 第一层：交接协议（P0 立即做）
每次长任务结束后，自动生成结构化交接：
- 做了什么决定
- 改了哪些文件
- 还有什么没做完
- token 花了多少

存到 memory 里，下个会话直接加载。

### 第二层：代码读取分层（P0）
不一次读 500 行，改成：
1. 先用 search_files 找文件签名
2. 再用 read_file(limit=50) 读关键段
3. 需要时才读完整文件

跟 SigMap/SDL-MCP 的思路一致。

### 第三层：记忆提取守护进程（P1）
用 cron job 定期扫最近的会话，自动提取：
- 用户偏好变化
- 项目结构变化
- 踩过的坑和解决方案

参考 Continuous-Claude 的 daemon 模式。

### 第四层：上下文预算可视化（P1）
每次工具调用后输出：
- 本回合 token 消耗
- 会话累计 token
- 缓存命中率

像 OpenClaw 的 per-agent cost 一样透明化。

### 第五层：抗 compaction 策略（P2）
在 compaction 之前先 extract 关键信息 → 存到 skill/memory → compaction → 新会话加载知识库。不要裸 compact。

---

## OnlyTerp 优化指南精华（27 章，515⭐）

来自 [OnlyTerp/hermes-optimization-guide](https://github.com/OnlyTerp/hermes-optimization-guide)，持续跟进 v0.18。

### Curator 维护（Part 22）

v0.12 引入的 Curator 自动维护技能库，防止垃圾堆积：

```bash
hermes curator run --dry-run    # 预览会删什么
hermes curator run              # 执行清理
hermes curator enable           # 开启 7 天循环
```

规则：
- 固定生产 runbook 和自己常用的技能
- 让 Curator 归档重复/过时的 agent 创建技能
- 升级后先 dry-run 看看
- v0.17 起 LLM 合并改为可选，日常清理零 token

### TUI 日常操作（Part 22）

```bash
hermes --tui
```

关键指令：
- `/steer <约束>` — 中途纠正方向
- `/queue <任务>` — 排队下一个任务
- `/background <提示>` — 后台独立研究
- `/resume` — 从历史会话恢复，按 d 删除过期会话
- `/reload` — 改完 .env 后热重载，不用重启

### 辅助模型省钱大法（Part 20）

最大的隐性成本不是主模型，是那些默默跑的后台任务。把压缩、网页提取、视觉等辅助任务全丢给便宜模型：

```yaml
auxiliary_models:
  compression:
    provider: google
    model: gemini-3.1-flash
  web_extract:
    provider: google
    model: gemini-3.1-flash
  vision:
    provider: google
    model: gemini-3.1-flash
```

月费可从 $50+ 压到 $5 以下。

### 压缩调优（Part 6）

v0.18 已修复 context_compressor 静默丢数据的 bug。调优参数：

```bash
hermes config set compression.threshold 0.50   # 触发点
hermes config set compression.target_ratio 0.20  # 压缩到原来的 20%
hermes config set compression.protect_last_n 20  # 保护最近 N 条消息
```

激进省钱：threshold 0.35，protect_last_n 12。

### Kanban 持久化执行（Part 23）

`delegate_task` 适合短期分叉，但活一长就丢。用 Kanban：

```bash
hermes kanban init
hermes dashboard   # 打开看板页面
```

Kanban 优势：
- 任务持久化到 SQLite，重启不丢
- 支持阻塞/解阻塞/评论
- 人工反馈一等公民
- 多 Worker 通道：研究员→分析师→写手 流水线

### 安全加固配置（Part 19）

生产环境四层防护：
1. 平台层 — `TELEGRAM_ALLOWED_USERS` 白名单，默认拒绝
2. 审批层 — `approvals: mode: manual`，cron 一律 deny
3. 工具层 — `command_allowlist` 收紧 shell
4. 密钥层 — `security: redact_secrets: true`

### 可观测性（Part 20）

```bash
hermes plugins enable observability/langfuse
# 设好 HERMES_LANGFUSE_* 环境变量
```

不要自己在 config.yaml 里加成本告警逻辑，交给 Langfuse/Helicone 做。

## 与其他技能的关系

- `sigmap-code-grounding` — 代码上下文压缩
- `sdl-mcp-context-budget` — 上下文光圈梯子
- `memory-mesh` — 记忆系统 2.1
- `code-minimalism-toolchain` — 少写代码省 token
- 本条技能是**总纲**，把上面的串起来

## OpenClaw 知识桥接

Hermes 的 skills 和 memory 可桥接到 OpenClaw（两者同源，都是 OpenClaw 运行时）。

### 桥接文件（2026-07-05 已验证）
| Hermes | OpenClaw 目标 | 内容 |
|--------|-------------|------|
| memory (user profile) | `~/.openclaw/workspace/USER.md` | 用户画像、偏好、环境 |
| memory (key facts) | `~/.openclaw/workspace/MEMORY.md` | 项目路径、API key、核心决策 |
| skills 精华 | `~/.openclaw/skills/hermes-bridge/SKILL.md` | 极简铁律、上下文分层、MCP 速查 |

### 桥接方法
```bash
mkdir -p ~/.openclaw/skills/hermes-bridge
# 写入 USER.md、MEMORY.md、SKILL.md
# 格式简化：去掉 YAML frontmatter，保留核心内容
# Windows 路径用 /c/Users/... 格式
```

### 注意事项
- OpenClaw workspace 在 `~/.openclaw/workspace/`，不是 `D:\Hermes\`
- 不要覆盖 OpenClaw 原有的 SOUL.md / AGENTS.md，只追加
- OpenClaw skill 格式比 Hermes 简化，不需要 triggers 和 YAML frontmatter

## 参考

- Continuous-Claude: https://github.com/parcadei/Continuous-Claude-v3
- OpenClaw 优化指南: https://github.com/OnlyTerp/openclaw-optimization-guide
- Memoria (记忆管理): https://github.com/matrixorigin/Memoria
- Whale (98% 缓存命中率): https://github.com/usewhale/Whale
