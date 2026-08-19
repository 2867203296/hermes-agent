# mcp-chrome 接入实录 (2026-07-02)

## 关键发现

**mcp-chrome 的 HTTP transport 不需要 bridge！**

Chrome 扩展内置了 streamable HTTP server（端口 12306）。`mcp-chrome-bridge` 只用于 stdio 模式（给 Claude Code / Codex 等 CLI 工具），Hermes 用 HTTP transport 完全不需要它。

## 安装步骤（最终可行方案）

### 1. 下载扩展
从 GitHub Releases 下载 `chrome-mcp-server-*.zip`（~11MB），解压到本地目录。

国内镜像下载：
```bash
curl -L -o chrome-mcp-server.zip \
  "https://ghfast.top/https://github.com/hangwin/mcp-chrome/releases/download/v1.0.0/chrome-mcp-server-1.0.0.zip"
```

### 2. 加载扩展
Edge: `edge://extensions/` → 开发人员模式 → 加载解压缩的扩展 → 选解压目录
Chrome: `chrome://extensions/` → 同上

### 3. 点击 Connect
扩展图标 → Connect 按钮，启动内置 HTTP server（127.0.0.1:12306）

### 4. Hermes 配置
```yaml
mcp_servers:
  chrome:
    url: "http://127.0.0.1:12306/mcp"
    timeout: 60
```

配置后 `/reload-mcp` 加载，工具自动以 `mcp_chrome_*` 注册。

## bridge 安装的坑（仅 stdio 模式需要）

- **better-sqlite3 编译失败**：需要 VS Build Tools + Python
- **Node 24 无预编译二进制**：降级 Node 22 LTS 秒装
- **文件锁残留**：失败后需手动删 `%AppData%/npm/node_modules/mcp-chrome-bridge`

## browser-use 安装实录

- PyPI 有国内镜像（清华/阿里云），可以装
- 60 个依赖，首次安装 ~5 分钟
- pydantic-core 版本冲突需重启 Hermes 解决（文件被进程锁）
- 安装命令：`pip install browser-use -i https://pypi.tuna.tsinghua.edu.cn/simple`

## 三种 Computer Use 方案终态

| 方案 | Hermes集成方式 | 浏览器 | 优势 |
|------|--------------|--------|------|
| cua-driver | 内置 computer_use 工具 | N/A（桌面） | 操控所有桌面应用 |
| browser-use | terminal 调 Python 脚本 | Playwright 隔离 | 编程灵活、批量自动化 |
| mcp-chrome | MCP HTTP transport | 用户真实浏览器 | 复用登录态、即装即用 |
