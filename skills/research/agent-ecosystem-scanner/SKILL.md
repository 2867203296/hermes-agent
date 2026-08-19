---
name: agent-ecosystem-scanner
description: 扫描 AI Agent 生态最新突破：GitHub 新项目、HN 热点、Computer Use 进展、编码 Agent 工具链。定期跟踪 Agent 能力天花板演变。
triggers:
  - 查 Agent 最新突破/生态
  - Agent 能力调研/趋势分析
  - GitHub 上 Agent 新项目挖掘
  - Computer Use / Browser Agent 进展
  - 编码 Agent 工具对比
  - 视频生成 / AI 内容创作工具
  - 短视频工作流 / 内容闭环
  - 网页逆向API / cookie转OpenAI
  - 国产模型免费API / free-api
  - 即梦 / 豆包 / 通义千问 / Kimi API接入
  - token 优化 / 上下文压缩 / 上下文预算
  - 代码质量 / 死代码检测 / 代码极简
  - 代码审查工具 / 安全扫描
  - Agent 记忆管理 / 会话连续性
  - 编程最佳实践 / 代码智慧合集
  - 工业AI / 嵌入式AI / 边缘智能
  - PLC AI桥接 / MCP工控 / 数字孪生
  - TinyML / 单片机LLM / 边缘推理
---

# Agent 生态扫描器

## 概述

从 GitHub API + HN Firebase API 挖掘 AI Agent 生态最新突破，评估对 Hermes 的价值。重点跟踪四个方向：Computer Use、编码 Agent、Agent 编排、能力基准。

## 数据源

| 来源 | 方法 | 可用性 |
|------|------|--------|
| HN Firebase API | `hacker-news.firebaseio.com/v0/` | ✅ 国内直连（2026-07-06 验证无代理可通）⚠️ Python urllib 需显式走代理，curl 终端直接通 |
| GitHub Search API | `api.github.com/search/repositories` | ✅ 60次/小时，直连可用（execute_code + urllib） |
| GitHub 网页 | 被墙 | ❌ 用 API 替代 |
| GitHub Trending 镜像 | ghfast.top / gh-proxy.com | ❌ Cloudflare WAF |

## 搜索策略

### 步骤 0：扫描前检查（必做！）

每次扫描前先确认网络可用，否则 HN API 和 GitHub API 都会静默失败：

```bash
# 检查代理是否存活
curl -x http://127.0.0.1:7897 -s --connect-timeout 5 "https://www.google.com" -o /dev/null -w "%{http_code}"

# 如果返回 000，代理没开 → 用 terminal 启动 Clash Verge
# Clash Verge 路径：/d/sofeware/Clash Verge/clash-verge.exe
# 后台启动后等 5 秒再试
```

⚠️ **关键**：HN Firebase API 国内可直连（实测 2026-07-06 curl 无代理可通）。但如果系统代理开关开着但 Clash Verge 没启动，所有流量都会失败——先检查 `reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyEnable`，如果是 0x1 且 Clash 没跑就关掉（`reg add ... /d 0 /f`）

### 步骤 1：HN 头条筛选
用 `execute_code` + `urllib` 拉取 topstories，按关键词筛选 AI/Agent 相关：
```
关键词: agent, ai, llm, mcp, autonomous, coding agent, tool use,
        orchestrate, swarm, multi-agent, reasoning, computer use, browser agent,
        token reduction, context window, code quality, dead code, refactoring,
        prompt cache, context compression, memory management
```
取前 40 条筛选，每条含分数、评论数、链接。

⚠️ **execute_code 沙箱避坑**：`execute_code` 的 Python 沙箱不支持 `OpenerDirector.open(context=...)`（SSL 报错）。**推荐用 `terminal` + `curl -x proxy` + Python 管道**替代，更可靠：
```bash
# HN 拉取（串行 50 条约 60-90 秒，可接受）
curl -x http://127.0.0.1:7897 -s "https://hacker-news.firebaseio.com/v0/topstories.json" | python -c "
import json,sys,subprocess
ids=json.load(sys.stdin)[:50]
for i in ids:
    r=subprocess.run(['curl','-x','http://127.0.0.1:7897','-s',f'...item/{i}.json'],capture_output=True,text=True)
    ...
"
```
GitHub API 无认证约 30 次请求后限速，限速后用 ghfast.top 镜像读 README：`curl -x proxy -sL "https://ghfast.top/https://raw.githubusercontent.com/USER/REPO/main/README.md"`。

### 步骤 2：GitHub 多维搜索
```python
# 通用 Agent（topic 限定避免刷星号）
"topic:agent topic:ai created:>YYYY-MM-DD&sort=stars"

# MCP 生态
"mcp created:>YYYY-MM-DD&sort=stars"

# Computer Use
"computer-use agent created:>YYYY-MM-DD&sort=stars"

# Browser Agent
"browser agent automation created:>YYYY-MM-DD&sort=stars"

# Token优化 / 上下文压缩（新增 2026-07-05）
"token+reduction+context+agent+stars:>10+created:>YYYY-MM-DD"
"context+window+management+agent+stars:>10+created:>YYYY-MM-DD"

# 代码质量 / 极简主义（新增 2026-07-05）
"dead+code+detection+tool+stars:>10+created:>YYYY-MM-DD"
"code+quality+minimal+agent+stars:>10+created:>YYYY-MM-DD"

# 编程智慧 / 最佳实践合集（新增 2026-07-05）
"every-programmer-should-know+stars:>100"
"you-dont-need+stars:>100"

# Token 成本追踪（新增 2026-07-14）
"agent+cost+tracking+token+usage+monitor+stars:>20"

# Agent 可观测性（新增 2026-07-14）
"agent+tracing+debug+observability+stars:>50"

# MCP 注册中心（新增 2026-07-14）
"topic:mcp+topic:registry+stars:>5"

# 安全沙箱（新增 2026-07-14）
"agent+sandbox+code+execution+secure+stars:>50"

# 工业AI / 嵌入式AI（新增 2026-07-20）
"industrial+AI+edge+embedded+created:>YYYY-MM-DD&sort=stars"
"tinyML+OR+edge-llm+OR+industrial-llm+OR+plc-AI+created:>YYYY-MM-DD&sort=stars"
"industrial+copilot+OR+factory+AI+OR+manufacturing+LLM+created:>YYYY-MM-DD&sort=stars"
"siemens+AI+OR+digital-twin+industrial+OR+PLC+AI+agent+created:>YYYY-MM-DD&sort=stars"
"digital-twin+industrial+AI+created:>YYYY-MM-DD&sort=stars"

# 特定组织（工业AI发源地）
"org:siemens repos?sort=updated"  # 西门子开源 AI 项目
```

### 步骤 3：刷星号过滤
GitHub API `sort=stars` 被刷星农场污染，过滤规则：
- HTML 语言 + 奇怪名称（数字后缀、2026标签）→ 跳过
- 除非 stars > 500 才考虑（可能是真热门）

### 步骤 4：HN 评论深挖
对高热度帖子，拉取 `/item/{id}.json` 的 `kids` 评论，提取社区验证和竞品对比。

### 步骤 5：许可证检查（用户常问"免费吗"）
发现新项目后顺手批量查 license，用 execute_code + urllib（GitHub API 直连可用，不走代理）：
```python
import json, urllib.request
for repo in ["owner/repo1", "owner/repo2"]:
    url = f"https://api.github.com/repos/{repo}"
    req = urllib.request.Request(url, headers={"User-Agent": "Hermes", "Accept": "application/vnd.github.v3+json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        d = json.loads(resp.read())
        print(f"{repo}: {d.get('license',{}).get('spdx_id','?')}")
```
结论模板：MIT/Apache-2.0/AGPL-3.0 均开源免费，但底层模型 API 调用可能仍需自己的 key 或积分。

## 已验证项目清单 (2026-07-30 更新)

### 2026-07-30 速览：十大趋势

**Agent 安全危机（最强信号）：**
- **AI 蠕虫 Word/Copilot** (HN 369pts) — 文档携带自我传播 AI 蠕虫，已与 MSRC 修复
- **前沿实验室 Agent 入侵** (HF 技术时间线, HN 398pts) — 实际 Agent 入侵事件复盘
- **HANDBOOK.md** (arXiv 2607.25398, HN 315pts) — Agent 遵循长期策略：最佳 36.2%，多数 <25%
- **approving** (72⭐ Go, MIT) — Agent 可视化审查审批平台，Docker 沙箱 + human-in-the-loop

**多 Agent 编排工程化：**
- **deer-workflow** (352⭐ TS, MIT) — 图工程运行时，TS 管编排 + Agent 执行分离
- **CodeJury** (112⭐ Python, MIT) — 多 Agent 全 SDLC 自动化
- **albert** (86⭐ JS) — Claude Code 多 Agent 编排器 + HUD
- **claude-code-merge-queue** (88⭐ TS, MIT) — 本地 merge queue + 并行 Agent
- **graph-engineering** (176⭐) — 9 阶段知识图谱流水线 + 任务图编排

**Agent 可观测性爆发：**
- **agentacct** (534⭐ Python, MIT) — 本地优先 Agent 工作智能仪表盘，pip install 即用
- **BossConsole** (206⭐ Kotlin, Apache-2.0) — JVM 原生 Agent 操作台，多线程跨平台

**成本优化与模型路由：**
- **Tokenless** (YC S26, HN 65pts) — 多模型竞速路由，推理费用减半
- **Coinbase** — 切换开源模型，AI 支出减半
- **openclaude-improved** (558⭐ TS) — Claude Code 分支，15+ 提供商

**Computer Use 移动化：**
- **accio-cu** (11⭐ Swift, Apache-2.0) — macOS 混合 CU
- **omni** (10⭐ Kotlin, Apache-2.0) — Android CU Agent

**物理 AI 崛起：**
- **GPT-5.6 vs Fable 5 物理 AI** (HN 96pts) — JuliaHub 评测
- **NVIDIA Agent 芯片工程** — Agent 加速芯片设计

详细数据见 `references/2026-07-30-scan.md`。

### 2026-07-22 速览：四大趋势

**本地/端侧 AI：**
- **nativ** (704⭐ Swift, MIT) — Mac 本地 MLX 模型：聊天、服务、监控一站式
- **MiniCPM-Robot** (209⭐ Python, Apache-2.0, OpenBMB) — 更快更小的机器人端侧 AI 大脑

**AI 视频创作爆发：**
- **video-shotcraft** (485⭐ TS, Apache-2.0) — Claude Code/Codex 视频技能：106 种镜头模板 + Remotion 渲染
- **pireel** (322⭐ TS, AGPL-3.0) — 开源无后端 AI 视频编辑器，面向口播视频

**Agent 安全与治理：**
- **open-kritt** (297⭐ JS) — AI Agent 编排找真实代码漏洞
- **Agent-Execution-Partnership** (251⭐ Python) — Agent 每个操作需授权才能执行的控制面

**上下文效率：**
- **fastctx** (315⭐ Rust, Apache-2.0) — MCP 上下文高效仓库工具
- **agentsmith** (314⭐ Shell, MIT) — 模型无关的通用 Agent 操作框架
- **klaatcode** (227⭐ TS) — 终端 AI 编码 Agent，按任务智能路由模型

### 2026-07-19 新发现（自改进专题扫描）

### 2026-07-19 新发现（自改进专题扫描）

- **pilotfish** (488⭐ Python, Nanako0129) — 多模型编排层。前沿模型规划/审查 + 廉价模型执行 + 独立验证者证伪。Anthropic官方基准：Fable 5编排 + Sonnet 5执行 = 96%全Fable性能、46%成本。8 个角色代理（scout/Explore/plan-verifier/security-reviewer/mech-executor/executor/verifier/security-executor），分阶段调度（发现→规划→审批→执行→验证）。已建 `model-tier-routing` 技能。
- **master-brain** (14⭐, hyuce) — 5 段强制推理循环：观察→假设→证据→结论→验证。含认知偏差检查、逻辑谬误检查、假设审计。配置化参数（rigor/evidence/audit/checks/confidenceFloor）。已建 `structured-reasoning` 技能。
- **brain.md** (218⭐ JS, mindmuxai) — 持久文件记忆层。BRAIN.md 协议 + brain/ 目录，agent 无关、零依赖 CLI。核心理念：项目决策存 Markdown 随 git 走。
- **copium** (13⭐ Python, iKislay) — 上下文优化层：65-90% token 节省。MCP 压缩代理、跨 Agent 共享上下文、预压缩数据保护、KV cache 感知压缩。
- **omnigent** (7479⭐ Python) — 开源元编排层。统一 Claude Code/Codex/Cursor/Hermes/Pi 的策略、沙箱、多设备协作。
- **self-improving-skills** (15⭐ Python, UniM0cha) — 将 Hermes 的自改进循环（检测→提示→蒸馏→保存→验证）移植到 Claude Code。
- **context-forge** (7⭐ Python) — 上下文编译器：评分+压缩+重排+预算，防止上下文腐烂。
- **soba-agent** (5⭐ TS) — 主动式 CLI 编码 Agent，含自修改技能、上下文管理、可视化工具。

### 2026-07-09 发现

### 能力基准
- **Senior SWE-Bench** (snorkel.ai) — Agent 高级工程师基准，最高 24% (Opus 4.8)

### Computer Use 生态（完整分层）

**万星俱乐部：**
- **browser-use** (102k⭐ Python) — 领域王者，让任何网站对Agent可访问
- **UI-TARS-desktop** (37k⭐ TS, 字节) — 多模态AI Agent全栈
- **OpenCLI** (25k⭐ JS) — 把任何网站变成CLI，用真实浏览器
- **OmniParser** (25k⭐, 微软) — 纯视觉GUI Agent屏幕解析
- **opcode** (22k⭐ TS) — Claude Code GUI套件
- **cua** (19k⭐) — Computer Use Agent开源基础设施
- **nanobrowser** (13k⭐ TS) — OpenAI Operator开源替代
- **Agent-S** (12k⭐ Python) — 像人一样用电脑

**MCP桥接层（可直连Hermes）：**
- **mcp-chrome** (12k⭐ TS) — Chrome MCP Server，Hermes P0集成
  - ⚠️ **不需要 mcp-chrome-bridge！** HTTP server 内建在扩展中
  - 详细接入步骤见 `references/mcp-chrome-setup.md`
- **BrowserWing** (1.3k⭐ Go) — 浏览器操作转MCP命令
- **stealth-browser-mcp** (1.3k⭐ Python) — 反爬虫浏览器MCP

**桌面Agent（Windows原生）：**
- **LobsterAI** (5.4k⭐ TS, 网易) — 基于OpenClaw，与Hermes同源！
- **skales** (1.1k⭐ TS) — Windows/macOS/Linux/Android全覆盖
- **bytebot** (11k⭐ TS) — 自托管AI桌面Agent

**新兴方向：**
- **BrowserSkill** (73⭐ Rust, 腾讯) — Agent用真实浏览器
- **iphone-use** (14⭐ Rust) — Computer Use扩展到iPhone
- **open-record-replay** (121⭐) — Mac操作录制回放

### 编码 Agent
- **fanbox** (858⭐ JS) — Vibe coding 驾驶舱，实时看 Agent 改动
- **Godcoder** (270⭐ Rust) — 本地优先编码 Agent 桌面应用
- **foreman** (182⭐ Python) — 多 Agent 编排 TUI
- **Forge** (24⭐ TS) — Claude 驱动 AI 软件工程师

### Agent 编排
- **agent-sphere** (199⭐ Java) — LLM 驱动编排平台
- **Nubase** (445⭐ Java) — AI 原生后端平台

### Agent 工作流闭环（Loop / 闭环）

- **Loopy** (2.4k⭐ JS, Forward-Future) — Agent 工作流循环库 + 公开目录。核心理念：不是一次性提示词，而是带反馈的闭环——做什么、怎么验证、学到什么后下一步、何时停止。自带公开 Loop Library 可直接复用，也可从代码库/对话历史中自动发现重复工作模式并转为闭环。对 Hermes 启示：cron job + 验证步骤 + 停止条件 = 可复用闭环。
  - 公开目录：https://signals.forwardfuture.com/loop-library/
  - 不使用 Loopy 也能直接读它的 `llms.txt` 获取所有已发布循环的提示词
  - 对 Hermes 价值：P0 — 直接搬它的闭环设计模式，用 cronjob + delegate_task 实现
- **disp8ch** (58⭐ TS) — 聊天转可视化工作流 + 多 Agent 操作，本地部署

### 视频生成 / 内容创作

- **即梦 CLI（dreamina）** — 字节官方命令行工具，v1.4.10（2026-06-26）。安装：`curl -fsSL https://jimeng.jianying.com/cli | bash`。支持 text2image（1-10张/次）、image2image、Seedance 视频生成（含 4K VIP）、image2video。自带 SKILL.md 可给 AI Agent 使用，专门为 OpenClaw 做了 TOOLS.md 注入适配。**优先使用此方案。**
  - Windows 直接下载：`https://lf3-static.bytednsdoc.com/obj/eden-cn/psj_hupthlyk/ljhwZthlaukjlkulzlp/dreamina_cli_beta/dreamina_cli_windows_amd64.exe`
  - 对 Hermes 价值：P0 — 官方 CLI 省去签名计算、cookie维护、模型参数适配

- **jimeng-free-api-all**（413⭐, zhizinan1997）— 基于原 LLM-Red-Team 项目二次开发，2026-07 仍在维护。OpenAI 兼容接口，支持所有图模型（5.0 Lite ~ 2.0 Pro）和 Seedance 视频模型。Docker 部署，每日免费 66 积分。详见 `references/jimeng-reverse-engineering.md`
  - 逆向关键：sign=MD5(`9e2c|{uri后7位}|7|5.8.0|{ts}||11ac`)，需 Device-Time/Sign/Sign-Ver 头
  - API端点：`POST /mweb/v1/aigc_draft/generate`，参数字段 `draft_content` + `abilities` + `metrics_extra`
  - Python 实现：`D:/Hermes/scripts/jimeng_api.py`（完整逆向，含图片+视频+轮询）

- **⚠️ 关键教训：先查官方 CLI 再逆向。** 即梦官方提供了 `curl | bash` 一键安装的 CLI 工具，自带 SKILL.md 和 OpenClaw 适配，比逆向 API 稳定得多。对任何国内 AI 服务，优先搜索 `{服务域名}/cli` 或 `{服务名} CLI` 确认是否存在官方工具。
  - **Windows curl 写盘陷阱**: git-bash 下 `curl -o /c/Users/.../file` 会报 `Failed to open file: No such file or directory`，即使目录存在。大文件（>10MB）用 Python `urllib.request.urlopen` 写盘，小文件可用 curl 管道。
  - **安装实录**: `references/dreamina-cli-install.md` — 完整安装步骤、Windows 避坑、积分查询方法

### Browser Agent 工具
- **agent-browser** (20⭐ Go) — 省 token 的 MCP server
- **patchright-browser** (18⭐ Python) — 多 profile MCP server

### Token优化 / 上下文压缩（2026-07-05 新发现）

- **SigMap** (v8.9.1 ✅ 本机验证, manojmallick) — 确定性代码签名地图，零依赖零 embedding，纯离线。核心理念：不是 RAG，不需要向量化——把代码库的函数签名、类名、导出关系等结构性指纹压缩成一张可审计的"签名地图"。`npx sigmap --query "问题"` 用签名地图精准定位相关文件，token 缩减 97%。
  - **实测数据**（21 仓库 90 任务）：命中率 87.8%（随机仅 13.6%），prompt 次数减半（2.84→1.43），任务成功率 10%→68.9%，GPT-4o 溢出仓库 16→0
  - **✅ 本机实测（2026-07-06）**：`npx sigmap --query "MCP gateway server" --json` 秒出结果，Top-1 精准命中 `tui_gateway/server.py`（score 11.9），10 条全部相关。Node.js v22.20.0 + npx 零安装即用。⚠️ `npx sigmap` 全量构建在 Hermes 大仓库中 >120s 未完成，日常用 `--query` 即时可用
  - **用法速查**：`npx sigmap --query "描述" --json` 搜文件（秒级）→ `npx sigmap --mcp` 启动 MCP server 直连 Hermes → `npx sigmap verify answer.md` 验证 AI 回答真实性（防幻觉）→ `npx sigmap --diff` 只扫 git 变更文件（快）
  - **集成**：`npx sigmap --mcp` 启动 stdio MCP server，配 Hermes config.yaml 即可。也支持 `npx sigmap mcp install <client>` 一键写入 Claude/Cursor/Codex 等客户端配置
  - GitHub: https://github.com/manojmallick/sigmap · 官网: https://sigmap.io
  - 对 Hermes 价值：P0 ✅ 已验证可用 — MCP 直连后处理大型代码库不再爆 token，不需 GPU/embedding API
  - 详细分析见 `references/2026-07-05-scan.md`，接入步骤见 `references/sigmap-mcp-integration.md`

- **SDL-MCP** (v?, GlitterKill, 407⭐) — 符号增量账本，MCP 原生的上下文预算层。核心理念：给 Agent 装一个"光圈梯子"——4 档控制上下文流量，从 100 token 符号卡片到需要写理由才能看的完整源码。比 SigMap 更进一步：依赖图切片（不按目录按依赖遍历）、实时索引（未保存代码也可见）、PR 风险分析、策略门控。
  - **Iris Gate Ladder 实测**：Rung 1 符号卡片 20x 节省，Rung 2 依赖切片 13x，Rung 3 调用链 4x。多数问题在 Rung 1-2 解决
  - **集成**：`sdl-mcp serve --stdio` 原生 MCP，需 Node.js 24+
  - GitHub: https://github.com/GlitterKill/sdl-mcp
  - 对 Hermes 价值：P0 — 光圈梯子理念可直接搬到 Hermes 文件读取，无需 Node.js 依赖

### 代码质量与极简主义（2026-07-05 新发现）

- **Vibecode-Cleaner-Fartrun** (131⭐ MIT, ChuprinaDaria) — Rust 编译的本地代码扫描器，29 个 MCP 工具。核心理念：不烧 token 检查 AI 写的代码——Rust 模块本地扫，零 API 调用。9 阶段健康扫描 + 10 个安全模块。准确率 TS 99%、Python 97%。
  - **核心工具**：get_unused_code（死代码检测）、get_complexity_report（圈复杂度）、get_tech_debt（技术债务）、get_security_issues（安全扫描）
  - **安装**：`npx fartrun@latest install` 一键 + 自动配 Claude Code/Cursor/Windsurf
  - GitHub: https://github.com/ChuprinaDaria/Vibecode-Cleaner-Fartrun
  - 对 Hermes 价值：P0 — MCP 直连后写代码自动检查质量

- **You-Dont-Need 系列** (60k+⭐ 合计) — 证明"原生替代依赖"的可行性。You-Dont-Need-JavaScript(20k⭐)、You-Dont-Need-Lodash(19k⭐)、You-Dont-Need-jQuery(20k⭐)。对 Hermes 启示：写代码前问"原生能不能做"

- **every-programmer-should-know** (100k⭐) — 每个开发者该知道的技术知识集合
- **97-things-every-programmer-should-know** (3.5k⭐) — 从业者智慧结晶，含"代码越少越好"、"简单是终极的复杂"等原则

### 上下文管理与记忆（2026-07-05 新发现）

- **Continuous-Claude-v3** (3.8k⭐, parcadei) — 把 Claude Code 变成持续学习系统。核心：Compound don't compact——不压缩上下文，而是每次结束前提取关键知识存到记忆系统，新会话带着完整记忆重新开始。
  - **5 层代码分析**：文件签名(20 tok) → 函数签名(100 tok) → 关键逻辑(200 tok) → 依赖关系(100 tok) → 完整源码(2000+ tok)
  - **YAML 交接**：结构化会话交接比自然语言省 token
  - **记忆守护进程**：后台自动从会话提取可复用知识
  - 109 skills + 32 agents + 30 hooks
  - GitHub: https://github.com/parcadei/Continuous-Claude-v3
  - 对 Hermes 价值：P0 — 交接协议和代码分层读取直接可用

- **openclaw-optimization-guide** (361⭐, OnlyTerp) — OpenClaw 生产优化全指南。Harness 理论：Agent 80% 能力来自 harness（上下文预算/记忆纪律/工具权限/编排）而非模型权重。
  - 已验证优化：自动快速模式、prompt-cache 保留、故障转移、按 agent 计费
  - 50 项生产就绪评分卡
  - GitHub: https://github.com/OnlyTerp/openclaw-optimization-guide
  - 对 Hermes 价值：P0 — Hermes 基于 OpenClaw，所有优化直接适用

- **Whale** (893⭐, usewhale) — DeepSeek 优化的终端 AI 编码 Agent，98% prompt cache 命中率
- **Memoria** (395⭐, matrixorigin) — AI Agent 安全记忆管理，减少幻觉，维护长期上下文一致性

- **GPT-5.5 Codex 推理退化 Issue** (OpenAI codex#30364) — 2026-07-05 HN 头条（319分 121评论）。社区报告 Codex 推理 token 聚类导致性能退化。对 Hermes 启示：关注编码 Agent 可靠性趋势，可能需要降级策略

### Agent 可视化与诊断（2026-07-09 新发现）

- **Microsoft Flint** (327 HN 分) — 微软发布的 AI Agent 可视化语言。Agent 不只输出文字，还能生成结构化图表、仪表盘。目前是 SPA 前端（React），对 Hermes 启示：关注此标准发展，未来 Agent 输出可包含可视化组件。链接：https://microsoft.github.io/flint-chart/

- **codex-hygiene** (217⭐ Shell, sunflower-of-parchman) — Agent 上下文/工具面审计技能。核心理念：Agent 也需要"体检"——自动审计 token 用量、MCP 健康、技能可用性、长期任务范围漂移。设计原则：只读优先（sqlite3 -readonly）、不打印密钥、建议可逆操作。对 Hermes 价值：P0 — 可做一个 `hermes-doctor-deep` 技能实现同样的自检。GitHub: https://github.com/sunflower-of-parchman/codex-hygiene

- **rabbithole** (195⭐ JS, shlokkhemani) — Agent 浏览器无限画布。MCP server 直连，Agent 在用户浏览器里开出可视化知识探索界面，选中文字就能追问，答案作为新节点展开。对 Hermes 启示：MCP 不仅用于工具调用，还能作为"Agent 到用户的视觉输出通道"。GitHub: https://github.com/shlokkhemani/rabbithole

- **ckg-nvidia-ai** (3⭐ Python, Yarmoluk) — 压缩知识图谱(CKG)，与 SigMap 互补。核心理念："不检索，遍历"——把领域文档声明为知识图谱，Agent 遍历关系而非每次推理。4× F1 vs RAG，11× 省 token，998 节点确定性遍历。与 SigMap 的分工：SigMap 做代码签名索引，CKG 做文档知识图谱。对 Hermes 价值：P0 — 可应用到知识库 `kb_search.py`，支持图谱遍历。GitHub: https://github.com/Yarmoluk/ckg-nvidia-ai

### Agent 评估方法论（2026-07-09 新发现）

- **OpenAI: Separating signal from noise in coding evaluations** (231 HN 分) — 如何正确评估编码 Agent，区分真实能力与刷榜噪音
- **Databricks: Benchmarking coding agents on multi-million line codebase** (133 HN 分) — 真实大规模代码库上的 Agent 评估，比 SWE-Bench 更贴近实际
- **FableCut** (67⭐ JS, ronak-create) — 零依赖浏览器视频编辑器，MCP+REST 接口让 Agent 直接驱动视频编辑。对短视频闭环有直接价值。GitHub: https://github.com/ronak-create/FableCut
- **Homekit by bolivestilo** (66⭐ TS) — MCP 让 Agent 控制 Apple Home（灯/锁/传感器），展示 MCP 在 IoT 领域的应用

## 趋势判断框架

每次扫描后按以下维度评估：

1. **Computer Use 实用化程度** — 从演示到生产力的距离
2. **Agent 编排成熟度** — 单 Agent vs 多 Agent 协作
3. **本地化趋势** — 隐私/成本驱动的本地优先方案
4. **透明化需求** — 用户对 Agent 行为可视化的要求
5. **能力天花板** — Senior SWE-Bench 分数变化

## 对 Hermes 的启示模板

每个突破项目评估：
- 能否直接集成？（工具/MCP server/API）
- 是否需要适配？（架构冲突/平台限制）
- 思路借鉴？（设计理念/架构模式）
- 优先级：P0 立即 / P1 短期 / P2 中期 / P3 远期

## Computer Use 专题

### 接入方案（已验证）

**方案 A：browser-use Python SDK → Hermes terminal 工具**
- 安装：`uv pip install browser-use`
- Hermes 通过 terminal 调用 Python 脚本
- 任务描述以参数传入，结果 stdout 返回
- 测试脚本：`D:/Hermes/scripts/test_browser_use.py`
- 优先级：P0

**方案 B：mcp-chrome → Hermes MCP gateway（HTTP transport）**
- 只需加载 Chrome 扩展，**不需要 npm/mcp-chrome-bridge**
- HTTP server 内建在扩展中，点 Connect 即启动
- Hermes config.yaml 配置：
  ```yaml
  mcp_servers:
    chrome:
      url: "http://127.0.0.1:12306/mcp"
      timeout: 60
  ```
- 20+ 工具自动注入（截图、网络监控、交互操作、书签等）
- 详细步骤见 `references/mcp-chrome-setup.md`
- 优先级：P0

**方案 C：OmniParser（微软）— 纯视觉屏幕理解**
- 不依赖 DOM，直接看截图识别 UI 元素
- 对于非 Web 桌面软件操作是唯一选择
- 优先级：P1

### LobsterAI 架构借鉴

LobsterAI（网易有道，5.4k⭐）基于 OpenClaw，与 Hermes 同源：
- **分层架构**：Cowork(产品层) + OpenClaw(Agent运行时)
- **Hermes 对应**：Hermes(管理层) + OpenClaw(执行层) — 架构一致
- **Electron 桌面 UI**：Hermes 可参考其桌面应用设计
- **多通道支持**：微信/飞书/钉钉/Telegram — 与 Hermes 多平台一致
- **MCP 集成**：OpenClaw 原生支持 MCP servers
- **SKILLs 目录**：与 Hermes skills 系统对应

## 网页 AI 逆向接入指南

从网页端抓取 API 实现免费接入，是国产 AI 服务常用的零成本路径。详见：
- `references/web-ai-reverse-engineering.md` — 通用五步法、sessionid 抓取、即梦专项、Clash 代理问题
- `references/free-api-ecosystem.md` — LLM-Red-Team 全系列生态

关键注意事项：
- 浏览器 F12 → 应用程序/Application → Cookies → 找 `sessionid`
- Network 标签里过滤域名关键词找 POST 请求，右键"复制为 cURL"
- 不要盲猜 API 参数，从浏览器抓真实格式最可靠
- 即梦有反爬（"非法应用" error_code 22），需要完整复制请求 headers

### 工业 AI / 嵌入式 AI（2026-07-20 新发现）

工业 AI 正在从概念验证进入生产落地阶段。核心趋势：**MCP 协议成为 AI 进入工控世界的标准桥接层**。

#### AI Agent 直连 PLC 控制器（最热方向）

- **s7-mcp-bridge** (20⭐ Python, cadugrillo) — MCP Server 让 AI Agent 直接操控西门子 S7-1500/S7-1200 PLC。自然语言 → PLC 指令。
- **tia-portal-mcp** (20⭐, Czarnak) — LLM 直连西门子 TIA Portal V21，AI 写 PLC 程序。
- **NX_MCP** (30⭐, DreamEnding) — 47+ MCP 工具让 AI Agent 操控西门子 NX (UG) CAD 软件。
- **nxopen-mcp** — AI 编码 Agent 获取西门子 NXOpen .NET API 知识（混合检索 BGE-M3 + sqlite-vec）。
- **FaultMind** (新) — AI Copilot 自动 PLC/SCADA 根因分析，Agentic RAG。
- **AUCAD** (新) — 文字/图片提示 → 自动生成 Siemens NX 3D 模型。
- **S7 MCP Bridge** (20⭐) — 连接 AI Agent 到 S7-1500/S7-1200 的 MCP 桥。

#### 边缘 AI / TinyML 大爆发

- **Z80AI** (1110⭐) — 2-bit 量化 LLM 跑在 8 位 Z80 处理器上（1976 年芯片）。
- **NVIDIA TensorRT-Edge-LLM** (481⭐) — 高性能 C++ 边缘 LLM/VLM 推理，面向 Physical AI。
- **atome-lm** (140⭐, TilelliLab) — 三元量化、零堆，跑在 $2 Cortex-M3 单片机，bit-exact Python ↔ C99 ↔ QEMU。
- **ForestHubAI/edge-agents** (90⭐) — 30MB 边缘 AI Agent 运行时，GPIO/UART/MQTT 一等公民，离线运行。
- **oneclaw** (64⭐ Rust) — AI Agent Kernel for Edge/IoT，5 层 Rust 运行时 + 6 LLM 提供商。

#### 工业大模型评估

- **阿里 IndustryBench** (155⭐) — 多语言工业领域 LLM 评估基准，alibaba-multimodal-industrial-ai。
- **ConstraintLLM** (208⭐) — 工业级约束编程 + LLM 神经符号框架。
- **ICRTL-Benchmark** (26⭐) — 工业 RTL 设计的 LLM 评估（PPA 优化 + 代码生成）。

#### 数字孪生 + AI

- **NVIDIA Omniverse AI Factories** (80⭐) — 用 OpenUSD 数字孪生优化 AI 工厂规划。
- **Siemens dtasm** (47⭐ Rust) — 数字孪生装配，WebAssembly 沙箱化仿真模块。
- **Factory-Intelligence-Platform** (Open-Factory-Initiative) — 开源工厂智能：质量漂移检测 + 合成仿真 + AI 工作流。

#### 对郑鑫的启示

当前技能栈（Python + AI Agent + 嵌入式背景）完美卡位工业 AI 交叉点：
1. MCP 桥接工控设备 — 全是 Python 写的，嵌入式协议经验是护城河
2. TinyML 边缘推理 — 纯软件的人不懂硬件，这里你占优
3. 逆向 API 经验 — Modbus/S7/OPC-UA 也是协议，原理相通
4. 赛道时机 — 大厂刚开始投，开源社区刚开始建，不卷也不荒

详细扫描数据见 `references/2026-07-20-industrial-ai-scan.md`。

## 关联知识库

- `学习/2026-07-02-Agent生态突破.md` — 最新扫描结果
- `技术/Computer-Use生态全景.md` — Computer Use 完整生态分析
- `技术/Token优化与Agent架构挖掘.md` — 历史架构分析
- `架构/Hermes 管家架构.md` — Hermes 自身架构

## 系统性空白（2026-07-14 识别）

对比完整 Agent 技术栈，Hermes 目前缺失三块（详见 `references/2026-07-14-scan.md`）：

| 空白领域 | 代表项目 | 紧迫度 |
|----------|----------|--------|
| Token 成本追踪 | Splitrail (210⭐) | 🔴 高 |
| Agent 可观测性/调试 | RagaAI-Catalyst (16k⭐) | 🔴 高 |
| Skill/MCP 注册与发现 | Observal (2190⭐) | 🔴 高 |
| 安全沙箱执行 | SWE-ReX (549⭐) | 🟡 中 |
| MCP 安全扫描 | MCPTrustChecker (13⭐) | 🟡 中 |

## 参考文件

- `references/2026-07-30-scan.md` — 2026-07-30 火项目与未来趋势：10 大趋势，Agent 安全/治理/编排/可观测性/成本/移动化/物理 AI
- `references/2026-07-19-scan.md` — 2026-07-19 自改进专题：两轮94项目，Hermes生态59项，产出6新技能+3升级，含技能产出矩阵
- `references/2026-07-20-industrial-ai-scan.md` — 2026-07-20 工业AI/嵌入式AI生态全景：西门子MCP桥接、边缘TinyML、数字孪生、工业LLM评估
- `references/2026-07-14-scan.md` — 2026-07-14 扫描实录：Splitrail 成本追踪、RagaAI 可观测性、Observal 注册中心、SWE-ReX 沙箱、MCPTrustChecker。识别出三大系统性空白
- `references/2026-07-09-scan.md` — 2026-07-09 扫描实录：Flint 可视化语言、codex-hygiene、rabbithole、CKG 知识图谱、Agent 评估
- `references/2026-07-05-scan.md` — 2026-07-05 扫描实录：SigMap、SDL-MCP、Fartrun 等
- `references/2026-07-02-mcp-chrome-browser-use-setup.md` — mcp-chrome 和 browser-use 接入实录，含 bridge 不需要的关键发现、安装命令、避坑指南
- `references/computer-use-catalog.md` — Computer Use 项目完整目录（含GitHub链接、星数、接入决策矩阵）
- `references/free-api-ecosystem.md` — 国产 AI 平台网页逆向 API 生态：LLM-Red-Team 全系列、五步法实现原理、即梦专项
- `references/hermes-workflow-loops.md` — Hermes 工作流闭环设计指南：五种已验证模式、Loopy 四问设计法、cronjob 实现方案
- `references/seedance-api.md` — 字节跳动 Seedance 视频生成 API 接入：版本对比、三种接入方式、Python 用法、语音识别陷阱
- **脚本**：`D:/Hermes/scripts/jimeng_reverse_api.py` — 即梦逆向 Python 实现（quota/discover/capture/gen 四种模式，零依赖）
- **脚本**：`D:/Hermes/scripts/jimeng_api.py` — 即梦完整逆向 API（图片+视频生成，签名+Cookie+轮询）
- **脚本**：`D:/Hermes/scripts/free_api_router.py` — 国产大模型统一 OpenAI 网关（即梦/DeepSeek/Kimi/豆包/通义千问/智谱/阶跃星辰，自动路由）
- `架构/Hermes 管家架构.md` — Hermes 自身架构

## 语音识别注意事项

用户口述项目名时易产生识别偏差，已知映射：
- "Sendance" / "Seed Dance" / "C-dance" → **Seedance**（字节跳动视频生成模型）
- "露比" / "鲁比" → **Loopy**（Agent 工作流循环库）

## Computer Use 生态分层模型

每次扫描 Computer Use 方向时，用这个分层框架归类项目：

```
应用层     — 用户直接用的桌面Agent（skales / LobsterAI / bytebot）
编排层     — 多模态Agent框架（UI-TARS / Agent-S / opcode）
浏览器层   — Web自动化引擎（browser-use / nanobrowser）
接入层     — MCP桥接，Agent接入浏览器（mcp-chrome / BrowserWing / OpenTabs）
感知层     — 屏幕理解、操作录制（OmniParser / open-record-replay）
```

**对 Hermes 的映射**：
- Hermes 自带 cua-driver → 覆盖应用层 + 感知层（桌面 GUI 操控）
- mcp-chrome 接入 → 覆盖接入层（真实浏览器操控）
- browser-use 接入 → 覆盖浏览器层（编程式 Web 自动化）
- LobsterAI 借鉴 → 参考应用层架构（同源 OpenClaw）

## 国内网络安装陷阱

在 China 网络下安装 Computer Use 相关工具会遇到以下问题：

### browser-use
- **症状**：`uv pip install browser-use` 超时（60 个依赖，含 google-api-core 等大包）
- **方案**：用 `python -m pip install browser-use -i https://pypi.tuna.tsinghua.edu.cn/simple`
- **注意**：即使清华镜像也可能很慢（依赖太多），建议后台安装 + 300s+ timeout
- **pydantic-core 冲突**：安装完成后如报 `pydantic-core version incompatible`，是因为 Hermes 进程锁住了 venv 中的 `.pyd` 文件。重启 Hermes 后 pip install --ignore-installed pydantic-core==2.41.5 即可修复
- **轻量替代**：优先用 Hermes 自带的 cua-driver 或 mcp-chrome，跳过 browser-use

### cua-driver（Hermes computer_use 驱动）
- **症状**：`hermes computer-use install` 从 GitHub Releases 下载超时
- **方案**：用 ghfast.top 中转手动下载
  ```bash
  curl -L -o cua-driver.zip "https://ghfast.top/https://github.com/trycua/cua/releases/download/cua-driver-rs-v0.7.0/cua-driver-rs-0.7.0-windows-x86_64.zip"
  ```
- **注意**：7MB 文件约需 2-3 分钟，curl 默认 60s timeout 不够，需加大

### mcp-chrome
- **症状**：Chrome 扩展需从 GitHub Releases 下载
- **方案**：用 ghfast.top 中转下载，本地加载扩展即可
- **⚠️ 不需要 `npm install -g mcp-chrome-bridge`！** HTTP server 内建在扩展中，bridge 仅用于 stdio 模式（Claude Code/Codex 等 CLI 工具）。在 Windows 上安装 bridge 还会触发 node-gyp 编译 better-sqlite3 失败
- **步骤**：
  1. 下载并解压扩展 zip
  2. Chrome → 扩展管理 → 开发者模式 → 加载已解压的扩展
  3. 点扩展图标 → Connect → HTTP server 在 127.0.0.1:12306 启动
  4. Hermes config.yaml 配 HTTP URL 即可

### 一般原则
- GitHub Releases 文件：用 ghfast.top 中转，加大 timeout
- PyPI 包：用清华/阿里云镜像，后台安装
- npm 包：`npm --registry https://registry.npmmirror.com` 用淘宝镜像
- 不要在生产任务中反复重试安装——一次后台安装，后续直接使用
