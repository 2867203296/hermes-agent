# mcp-chrome-bridge + Edge 安装全流程

## 前提

- 只有 Edge（没有 Chrome）
- 国内网络（GitHub 被墙、Google 被墙）
- Edge 路径：`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`
- Node 路径：`D:\sofeware\node\node.exe`

## 安装步骤

### 1. npm 全局安装桥接服务

```bash
npm install -g mcp-chrome-bridge
```

验证：
```bash
mcp-chrome-bridge --version  # 1.0.31+
```

### 2. 注册 Edge 原生消息主机

Chromium 路径（Edge 是 Chromium 内核）：
```bash
mcp-chrome-bridge register --browser chromium --force
```

然后手动复制到 Edge 路径：
```bash
mkdir -p "$APPDATA/Microsoft/Edge/NativeMessagingHosts"
cp "$APPDATA/Chromium/NativeMessagingHosts/com.chromemcp.nativehost.json" \
   "$APPDATA/Microsoft/Edge/NativeMessagingHosts/"
```

Edge 注册表：
```bash
reg add "HKCU\Software\Microsoft\Edge\NativeMessagingHosts\com.chromemcp.nativehost" \
    /ve /t REG_SZ \
    /d "%APPDATA%\Microsoft\Edge\NativeMessagingHosts\com.chromemcp.nativehost.json" /f
```

### 3. 获取扩展文件

**问题**：npm 包不含扩展（extension/），GitHub Releases 和 Chrome Web Store 均被墙。

**方案 A**（推荐）：nginx/代理下载 GitHub Releases 的 extension.zip

**方案 B**：从 npm dist 手动提取。`dist/cli.js` 不含扩展，但可导到已有浏览器的扩展目录。检查 Chrome 扩展 ID：`hbdgbgagpkpjffpklnamcljpakneikee`，在 `~/.hermes/` 下搜索。

**方案 C**（备用）：Playwright + Edge 无头模式（见 `browser-automation.md`），不需要扩展。

### 4. 加载扩展到 Edge

打开 `edge://extensions`，启用"开发人员模式"，点"加载解压缩的扩展"，选扩展目录。

强制安装（注册表）：
```bash
reg add "HKLM\Software\Policies\Microsoft\Edge\ExtensionInstallForceList" \
    /v 1 /t REG_SZ \
    /d "hbdgbgagpkpjffpklnamcljpakneikee;file:///D:/sofeware/cache/mcp-chrome/extension_raw" /f
reg add "HKLM\Software\Policies\Microsoft\Edge\NativeMessagingUserLevelHosts" \
    /v NativeMessagingUserLevelHosts /t REG_DWORD /d 1 /f
```

### 5. 配置 Hermes

`config.yaml` 中 MCP 服务器（推荐 stdio 模式，比 HTTP/SSE 稳定）：

```yaml
mcp_servers:
  chrome:
    command: D:/sofeware/node/node.exe
    args:
    - C:/Users/28672/AppData/Roaming/npm/node_modules/mcp-chrome-bridge/dist/mcp/mcp-server-stdio.js
    timeout: 120
    connect_timeout: 30
```

**不要用 HTTP URL 模式**（`url: http://127.0.0.1:12306/mcp`），SSE 传输在连接初始阶段不稳定，容易 500。

### 6. 重载

重启 Hermes 或在会话中 `/reload-mcp`。

## 验证

```bash
hermes mcp test chrome  # 应显示 27 工具
hermes mcp list         # chrome 应 ✓ enabled
```

## Pitfall：config.yaml 不能用 yaml.dump() 写

`yaml.dump()` 会打散多行字符串（platform_hints 的人设文本），破坏配置结构。

正确方式：Python 字符串替换或用 `hermes config set`。

## Pitfall：browser-use 包名陷阱

PyPI 上 `browser-use`（连字符）是 CLI 工具，不是 AI Agent 库。安装会降级 openai/pydantic/rich，破坏 Hermes。

不要装 `browser-use`。直接用 Playwright。
