# 浏览器 Cookie 提取方案

## 问题
从 Chrome/Edge 浏览器提取已登录网站的 cookie，用于 Free API Gateway 认证。

## 方案对比

### 方案 A: F12 手动复制 (最可靠)
- F12 → 应用程序(Application) → Cookies → 选择域名 → 复制 cookie 值
- **优点**: 100% 可靠，不需要额外工具
- **缺点**: 手动操作
- **适用**: 所有浏览器、所有网站

### 方案 B: SQLite 直接读取 (Edge/Chrome)
- Cookie 数据库路径:
  - Edge: `%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Network\Cookies`
  - Chrome: `%LOCALAPPDATA%\Google\Chrome\User Data\Default\Network\Cookies`
- **限制**: 浏览器运行时数据库被独占锁，`cp` 和 `sqlite3` 都会失败
- **解决**: 必须先关闭浏览器才能读取
- **代码**:
  ```python
  import sqlite3
  conn = sqlite3.connect('file:path/to/Cookies?mode=ro', uri=True)
  rows = conn.execute("SELECT host_key, name, value FROM cookies WHERE host_key LIKE '%domain%'")
  ```

### 方案 C: Playwright CDP 连接 (需远程调试)
- Edge 需要以 `--remote-debugging-port=9222` 参数启动
- 连接代码:
  ```python
  browser = p.chromium.connect_over_cdp('http://localhost:9222')
  ```
- **限制**: 用户需要关闭浏览器后重新以调试模式启动

### 方案 D: Playwright 启动新浏览器
- `p.chromium.launch(channel='msedge', headless=False)`
- **限制**: 新实例没有用户的登录态，需要重新登录

## 结论
对于日常使用，方案 A（F12 手动复制）最快最可靠。
方案 B/C/D 适合需要全自动化的场景，但各有局限。
