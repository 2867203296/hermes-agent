# mcp-chrome 接入 Hermes — 最小步骤

> 2026-07-02 实测 | 不需要 bridge

## 关键发现
mcp-chrome 的 HTTP MCP server **内建在 Chrome 扩展中**。
`mcp-chrome-bridge` npm 包仅用于 stdio 模式（CLI 工具），Hermes 用 HTTP transport 完全不需要它。
跳过 `npm install -g mcp-chrome-bridge` — 浪费时间。

## 步骤

### 1. 获取扩展
```bash
# 国内用 ghfast.top 镜像，11MB 约 90 秒
curl -L -o chrome-mcp-server.zip \
  "https://ghfast.top/https://github.com/hangwin/mcp-chrome/releases/download/v1.0.0/chrome-mcp-server-1.0.0.zip"
unzip chrome-mcp-server.zip -d mcp-chrome-extension
```

### 2. Chrome 加载
- `chrome://extensions/` → 开发者模式 → 加载已解压的扩展程序
- 点扩展图标 → Connect

### 3. Hermes 配置
```yaml
mcp_servers:
  chrome:
    url: "http://127.0.0.1:12306/mcp"
    timeout: 60
```

### 4. 重启 Hermes
工具自动注入，前缀 `mcp_chrome_*`，20+ 工具可用。

## 坑
- Chrome 必须保持运行
- GitHub 下载慢用 ghfast.top 镜像
- 不要在 Windows 上尝试 `npm install -g mcp-chrome-bridge`（需要 node-gyp + Python 编译 better-sqlite3，大概率失败）
