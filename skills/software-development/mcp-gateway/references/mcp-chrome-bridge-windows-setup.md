# mcp-chrome-bridge Windows 安装实录

## 环境

- OS: Windows 10
- Node.js: v22.20.0, npm 11.16.0
- Chrome: 已安装
- VS Build Tools 2026 (18.7.3): D:\Program Files (x86)\Microsoft Visual Studio\Build_Tools\
- MSVC: 14.51.36231

## 安装步骤

### 1. 前置：VS Build Tools

mcp-chrome-bridge 依赖 better-sqlite3 原生模块，需要 C++ 编译器。安装 VS Build Tools 时勾选"使用 C++ 的桌面开发"workload。

验证 compiler：
```python
import subprocess
vcvars = r"D:\Program Files (x86)\Microsoft Visual Studio\Build_Tools\VC\Auxiliary\Build\vcvars64.bat"
result = subprocess.run(
    f'cmd /c "call "{vcvars}" && cl"',
    capture_output=True, timeout=30,
    encoding="gbk", errors="replace",
    shell=True
)
# 期望输出: Microsoft (R) C/C++ Optimizing Compiler Version 19.51.36248
```

### 2. 安装 bridge

```bash
npm install -g mcp-chrome-bridge --registry=https://registry.npmmirror.com
```

国内用 npmmirror 镜像，否则可能超时。

### 3. 运行 postinstall（关键步骤）

npm 安装后 install scripts 可能没跑。检查 `extension/` 目录是否生成，没有就手动运行：

```bash
node "$(npm root -g)/mcp-chrome-bridge/dist/scripts/postinstall.js"
```

这个脚本做两件事：
- 下载/准备 Chrome 扩展文件
- 注册 Chrome Native Messaging host（写入 `%APPDATA%\Google\Chrome\NativeMessagingHosts\`）

### 4. 安装 Chrome 扩展（⚠️ 最可能卡住）

扩展来自 hangwin/mcp-chrome releases：`chrome-mcp-server-1.0.0.zip`（11MB）。

**不要用 terminal 通过 ghfast.top 下载**——对大文件（>1MB）速度只有几 KB/s，会超时。

正确做法：
- 让用户在 Chrome 浏览器中打开下载链接（用户浏览器可能有更快的网络或代理）
- 下载链接：`https://ghfast.top/https://github.com/hangwin/mcp-chrome/releases/download/v1.0.0/chrome-mcp-server-1.0.0.zip`
- 或者从 Chrome Web Store 搜索安装（更快）
- 解压后，Chrome `chrome://extensions/` → 开发者模式 → 加载已解压的扩展程序

### 5. Hermes 配置

```yaml
mcp_servers:
  chrome:
    url: "http://127.0.0.1:12306/mcp"
    timeout: 60
```

`/reload` 后生效，工具前缀 `mcp_chrome_*`。

## 踩坑记录

1. **postinstall 没自动跑**：npm 全局安装时 allow-scripts 检查会拦截，需手动运行 postinstall.js
2. **ghfast.top 大文件下载极慢**：API 请求（几 KB）正常，但 11MB 文件下载只有几 KB/s。大文件走用户浏览器
3. **Git Bash 不能跑 .bat**：`call` 是 cmd 内置命令，Bash 里必须用 `cmd /c` 或 Python subprocess
4. **vcvars64.bat 输出 GBK 编码**：subprocess 必须指定 `encoding="gbk"` 否则 UnicodeDecodeError
