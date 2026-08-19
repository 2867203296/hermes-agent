---
name: mcp-gateway
description: MCP 全栈：网关架构（4 meta-tools 省 89% token）、REST→MCP 零代码转换、Windows 问题修复、认证排障、Hermes 配置集成
version: 2.0.0
triggers:
  - "mcp gateway"
  - "meta mcp"
  - "MCP 网关"
  - "mcp orchestration"
  - "add mcp tool"
  - "REST to MCP"
  - "MCP setup"
  - "MCP 401"
  - "MCP auth"
  - "mcp troubleshoot"
  - "connect MCP"
  - "MCP startup"
  - "MCP validation"
  - "MCP health"
---

# MCP Gateway — 统一 MCP 技能

合并自：`meta-mcp-gateway` + `mcp-tool-orchestration` + `mcp-patterns` + `mcp-server-setup`

## 一、Meta-MCP 网关架构

4 个 meta-tool 替代 N 个独立工具定义，上下文固定 ~400 token（省 89%）。

```
Hermes ← MCP stdio → Gateway ← Backend MCP Servers (subprocess)
                             ← Capability JSON (REST APIs)
```

### 4 Meta-Tools

| Tool | 用途 |
|------|------|
| `gateway_list_servers` | 列出所有后端 + 状态 + 工具数 |
| `gateway_list_tools(server)` | 列出某后端的全部工具 |
| `gateway_search_tools(query)` | 跨所有后端关键词搜索 |
| `gateway_invoke(server, tool, args)` | 调用任意后端的任意工具 |

### Hermes 配置

```yaml
mcp_servers:
  gateway:
    command: "D:/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe"
    args:
      - "D:/Hermes/scripts/meta_mcp_gateway.py"
      - "--config"
      - "D:/Hermes/scripts/gateway.json"
    timeout: 120
    connect_timeout: 30
```

⚠️ `args` 必须用 YAML 列表格式，不要用字符串。`hermes config set` 存为字符串后需手动改 config.yaml。

## 二、添加能力

### REST API → MCP Tool（零代码）

编辑 `gateway.json` 的 `capabilities`：

```json
{
  "capabilities": {
    "service_name": {
      "base_url": "https://api.example.com",
      "headers": {"Authorization": "Bearer ..."},
      "timeout": 15,
      "endpoints": [
        {
          "name": "action",
          "method": "GET",
          "path": "/api/endpoint",
          "description": "对 Agent 的功能描述",
          "params": [{"name": "q", "type": "string", "required": true}]
        }
      ]
    }
  }
}
```

`/reload` 即生效，4 个 meta-tool 自动包含新端点。

### MCP Server Backend（完整协议）

```json
{
  "backends": {
    "server_name": {
      "command": "npx",
      "args": ["-y", "@scope/mcp-server-name"],
      "env": {"API_KEY": "value"}
    }
  }
}
```

## 三、何时用 Gateway vs 直连

| 场景 | 推荐 |
|------|------|
| 1-2 服务器，<10 工具 | 直连 MCP |
| 3+ 服务器，20+ 工具 | Gateway（省上下文） |
| 需要 REST API 转 MCP | Gateway |
| 需要跨后端搜索 | Gateway |
| 频繁变更工具集 | Gateway（热重载） |

## 四、认证排障

### `${VAR}` 插值陷阱

CLI 命令（`hermes mcp test`）不解析 `${ENV_VAR}` 占位符，会发字面量 `Bearer ${MCP_FOO_KEY}` → 401。Agent 主路径可以。

**解决**：直接硬编码 token 到 config.yaml，或用 `execute_code` + `subprocess.run` 绕过 shell 清洗。

### Linear MCP 示例

```yaml
mcp_servers:
  linear:
    url: https://mcp.linear.app/mcp
    auth: header
    headers:
      Authorization: Bearer lin_api_***
      Accept: application/json, text/event-stream
    connect_timeout: 90  # Linear 握手慢，需加大
    enabled: true
```

Token 在 https://linear.app/settings/api 创建。

### 诊断命令

```bash
hermes mcp list              # 状态总览
hermes mcp test <name>       # 测试连接
hermes mcp login <name>      # OAuth 重登
hermes config | grep mcp_servers  # 看原始配置
```

## 五、Windows 专有陷阱

- **args 格式**：`hermes config set` 存为字符串 → 手动编辑 config.yaml 转为 YAML 列表
- **Python 路径**：必须绝对路径 `D:/sofeware/python/...`，不用 `python3`
- **asyncio stdio**：Windows 下 `connect_read_pipe` 崩溃，v1.1+ 用线程 + 队列替代
- **connect_timeout**：慢服务（如 Linear 15s 握手）需调到 90s，否则启动时误报 failed

## 六、GitHub MCP 后端专有陷阱

### 搜索参数命名（422 错误）

`github_search_search_repos` 的参数名与其他工具不同：

| 你的直觉 | 实际参数名 |
|----------|-----------|
| `query` | `q` |
| `limit` | `per_page` |
| — | `sort`（stars/updated/forks） |
| — | `order`（asc/desc） |

正确调用：
```json
{"q": "agent caching optimization", "sort": "stars", "order": "desc", "per_page": 5}
```

用 `query` 或 `limit` 会直接 422 Unprocessable Entity。

### README 获取 404

`github_readme_get_readme` 经常返回 404，原因不明（可能是 API 路径解析问题）。**不要死磕，直接 fallback 到 terminal curl：**

```bash
# 通过 GitHub 镜像（国内可用）
curl -sL "https://ghfast.top/https://raw.githubusercontent.com/<owner>/<repo>/main/README.md"

# 或者 gh-proxy.com
curl -sL "https://gh-proxy.com/https://raw.githubusercontent.com/<owner>/<repo>/main/README.md"
```

常用镜像：`ghfast.top`、`gh-proxy.com`、`ghproxy.net`。优先用 `ghfast.top`（速度最快）。

## 六、安全

- 工具描述走网关透传——添加前检查注入风险
- 凭证放 `gateway.json` env vars 或 `.env`，不硬编码
- Gateway 作为 Hermes 子进程运行，同安全边界

## 七、mcp-chrome 浏览器 MCP（Windows 安装）

让 Agent 操作用户已登录的 Chrome。详见 `references/mcp-chrome-bridge-windows-setup.md`。

关键点：
- 需要 VS Build Tools（原生模块编译）
- npm 用 npmmirror 镜像安装
- postinstall 脚本需手动运行
- Chrome 扩展 11MB 下载勿用 ghfast.top（太慢），让用户用浏览器下

## 相关技能

- `native-mcp` — Hermes 原生 MCP 客户端
- `hermes-agent` — Hermes 自身配置、CLI 全命令
- `computer-use` — 桌面操控（含浏览器方案对比）

## 八、MCP 启动验证（v2.0 新增）— 借鉴 Claude Code mcp_server_errors

Claude Code v2.1.219 在启动时输出 `mcp_server_errors`，列出配置验证失败的 MCP 条目。

### 验证项目

| 检查项 | 问题 | 严重度 |
|--------|------|--------|
| 配置格式 | args 是字符串而非列表 | 🔴 致命 |
| 前后空格 | label/url/command 有隐藏空格 | 🟡 警告 |
| 命令路径 | npx/node/python 路径不存在 | 🔴 致命 |
| 端口冲突 | HTTP MCP 端口被占用 | 🔴 致命 |
| 环境变量 | `${VAR}` 未定义 | 🟡 警告 |
| 空凭证 | url 型 MCP 无 auth/headers | 🟡 警告 |
| 超时配置 | connect_timeout 太小（<30s）| 🟡 警告 |

### 诊断命令

```bash
# 查看启动验证结果
hermes mcp list
# 关注 status 列：✅ connected / ⚠️ warning / ❌ failed

# 查看具体错误
hermes mcp test <server_name>

# Gateway 自身的诊断
python D:/Hermes/scripts/meta_mcp_gateway.py --check
```

### 常见修复

```
❌ "args is not a list"
  → config.yaml 中 args: 改为 YAML 列表格式 ["-y", "@scope/server"]

⚠️ "leading whitespace in url"
  → 检查 url/command 值前后是否有多余空格

❌ "npx not found"
  → 用完整路径 "D:/sofeware/nodejs/npx.cmd"
```

## 九、MCP 健康检查（v2.0 新增）— 借鉴 Codex MCP recursion + OpenClaw memory-core

Codex 提高了 MCP 递归嵌套限制，OpenClaw 拆分了 memory-core 运行时。这意味着 MCP 不再是"配好就不管"的一次性设置，需要持续健康监控。

### 健康评分卡

| 维度 | 检查方式 | 健康阈值 |
|------|----------|----------|
| 连接延迟 | `hermes mcp test` | < 5s |
| 工具可用率 | `gateway_list_tools` | > 90% |
| 错误率 | 近 10 次调用 | < 20% |
| 超时率 | 近 10 次调用 | < 10% |
| 配置漂移 | gateway.json hash 比对 | 无未记录变更 |

### 自动修复策略

```
MCP 调用失败
  ↓
1次 → 重试（2s 后）
3次同工具 → 标记 degraded，search 替代工具
5次同服务器 → 标记 unhealthy，自动 reload
  ↓
仍失败 → 输出诊断报告，人工介入
```

## 十、Gateway 热重载增强（v2.0 新增）

旧方式：改 gateway.json → `/reload`（全量重启，丢失状态）。

新方式：
```bash
# 只重载变更的 capability，不影响其他后端
python D:/Hermes/scripts/meta_mcp_gateway.py --reload-capability <name>

# 只重载配置，不重启后端子进程
python D:/Hermes/scripts/meta_mcp_gateway.py --reload-config
```
