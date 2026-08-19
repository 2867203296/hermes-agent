# Edge 浏览器自动化 — 完整指南

> 2026-07-04 实战验证。用户只有 Edge（无 Chrome），国内网络环境。

## Playwright + Edge 无头模式

Edge 是 Chromium 内核，Playwright 原生支持。

### 安装

```bash
python -m pip install playwright
# 不需要 playwright install chromium，Edge 已预装
```

### 启动代码

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page()
    page.goto("https://www.baidu.com")
    print(page.title())
    browser.close()
```

### Pitfall：百度 headless 模式

百度在 headless 模式下输入框 `#kw` 不可见（`element is not visible` 错误）。**解决方案：直接用 URL 搜索参数**：

```python
import urllib.parse
url = "https://www.baidu.com/s?wd=" + urllib.parse.quote("搜索词")
page.goto(url, wait_until="domcontentloaded")
page.wait_for_timeout(2000)  # 等 JS 渲染
```

### Pitfall：User-Agent

Edge headless 的 UA 包含 `HeadlessChrome` 字样，某些网站可能区别对待。可自定义：

```python
context = browser.new_context(
    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
               "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0"
)
```

## browser_agent.py — Hermes 可调用的浏览器脚本

位置：`D:\Hermes\scripts\browser_agent.py`

用法：
```bash
python browser_agent.py "搜索词"          # 百度搜索，返回 JSON 结果
python browser_agent.py --url https://xxx.com  # 访问网页，返回标题+内容
python browser_agent.py --screenshot https://xxx.com  # 截图到 D:/Hermes/browser_screenshot.png
```

Hermes 通过 `terminal` 工具调用，读取 stdout JSON。

## mcp-chrome-bridge + Edge

### 架构

mcp-chrome-bridge 有两部分：
1. **Native Messaging Host**（npm 包）— 本地桥接服务
2. **浏览器扩展**（CRX）— 注入浏览器的扩展

### 安装 Native Host

```bash
npm install -g mcp-chrome-bridge
# 注册到 Edge
mcp-chrome-bridge register --browser chromium --force
```

### Edge 额外步骤

Chromium 注册只写 `HKCU\Software\Chromium\`，Edge 需要手动添加：

```bash
mkdir -p "$APPDATA/Microsoft/Edge/NativeMessagingHosts"
cp "$APPDATA/Chromium/NativeMessagingHosts/com.chromemcp.nativehost.json" \
   "$APPDATA/Microsoft/Edge/NativeMessagingHosts/"

reg add "HKCU\Software\Microsoft\Edge\NativeMessagingHosts\com.chromemcp.nativehost" \
    /ve /t REG_SZ \
    /d "$APPDATA/Microsoft/Edge/NativeMessagingHosts/com.chromemcp.nativehost.json" /f
```

### 扩展安装（国内无 Chrome 商店）

扩展 ID：`hbdgbgagpkpjffpklnamcljpakneikee`

1. 获取 CRX 文件（翻墙下载或从 npm 源码构建）
2. Edge 打开 `edge://extensions` → 开发者模式 → 加载解压缩的扩展
3. 或通过注册表强制安装：
```bash
reg add "HKLM\Software\Policies\Microsoft\Edge\ExtensionInstallForceList" /v 1 \
    /t REG_SZ /d "hbdgbgagpkpjffpklnamcljpakneikee;file:///D:\path\to\extension" /f
```

### 验证

```bash
mcp-chrome-bridge doctor       # 诊断
curl http://127.0.0.1:12306/ping  # 应返回 {"status":"ok","message":"pong"}
hermes mcp test chrome       # 应显示 27 工具
```

### config.yaml 配置（stdio 模式 — 推荐）

HTTP/SSE 模式（`url: http://127.0.0.1:12306/mcp`）在连接初始化阶段不稳定，容易 500。**推荐 stdio 模式**：

```yaml
mcp_servers:
  chrome:
    command: D:/sofeware/node/node.exe
    args:
    - C:/Users/28672/AppData/Roaming/npm/node_modules/mcp-chrome-bridge/dist/mcp/mcp-server-stdio.js
    timeout: 120
    connect_timeout: 30
```

**注意**：改传输模式后需**完全重启 Hermes**（不是 `/reload-mcp`），/reload-mcp 不会重新初始化传输层。

### Pitfall：browser-use 包名混淆

PyPI 上 `browser-use`（连字符）是 CLI 工具，不是 AI Agent 库。安装它会降级 openai/pydantic/rich，破坏 Hermes。

**不要装 `browser-use`。** 直接用 Playwright。
