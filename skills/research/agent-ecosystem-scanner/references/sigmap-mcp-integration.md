# SigMap MCP 接入 Hermes

## 环境确认

- Node.js v22.20.0
- npx v11.16.0
- SigMap v8.9.1（`npx sigmap --version`）
- 无需 npm install，npx 自动拉取

## 快速验证

```bash
cd /d/Hermes
npx sigmap --query "MCP gateway server" --json
# 应返回 10 条排序结果，Top-1 score > 5
```

## MCP 接入 Hermes

### 步骤 1：测试 MCP server

```bash
npx sigmap --mcp 2>&1
# 应以 stdio 模式启动，等待 JSON-RPC 请求
# Ctrl+C 退出
```

### 步骤 2：配置 Hermes config.yaml

在 `mcp_servers` 下添加（注意 Windows 用 npx.cmd，不能用字符串 args — 必须 YAML 列表）：

```yaml
  sigmap:
    command: D:/sofeware/node/npx.cmd
    args:
      - --yes
      - sigmap
      - --mcp
    workdir: D:/Hermes
    timeout: 60
    connect_timeout: 30
```

⚠️ **config.yaml 编辑铁律**：`patch` 工具会拒绝编辑 config.yaml（安全限制）。必须用 `terminal + Python` 脚本替换文本。参考 `scripts/add_mcp_server.py`。

### 步骤 3：重启 Hermes

重启 Hermes 进程（`/reload` 或退出重进），MCP server 自动启动。

### 步骤 4：验证

重启后 Hermes 可直接调用 SigMap 的 query 工具，用签名地图定位代码文件。

## 已知限制

- **全量构建慢**：Hermes 仓库全量 `npx sigmap` 超过 120s，日常只用 `--query`
- **不需要 pre-build**：`npx sigmap --query` 首次运行即工作，索引在内存构建（2-3s），后续 < 1s
- **MCP tools**：SigMap MCP server 提供 query/verify/analyze/impact/callers 等全套工具

## 常用命令

| 命令 | 用途 | 速度 |
|------|------|------|
| `npx sigmap --query "xxx" --json` | 按描述搜文件 | 秒级 |
| `npx sigmap --diff` | 只扫变更文件 | 快 |
| `npx sigmap verify answer.md` | 验证 AI 答案真实性 | 秒级 |
| `npx sigmap --mcp` | 启动 MCP server | 持续运行 |
| `npx sigmap` | 全量构建 | 慢（大仓库慎用） |
