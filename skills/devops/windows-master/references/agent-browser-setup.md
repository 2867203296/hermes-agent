# agent-browser Windows 安装全流程

Hermes 默认浏览器后端，替代系统 Chrome。无需装 Chrome，自带 Chromium 运行时。

## 安装步骤

### 1. 下载 agent-browser.exe

**代理优先原则**：用户有 Clash Verge 代理（127.0.0.1:7897），必须**先试代理**。代理偶尔暂时不通（exit code 7），等一两分钟重试即可恢复，不要因为一次失败就切到慢速镜像。

```bash
# ① 先验证代理是否通
curl -s --connect-timeout 10 -x http://127.0.0.1:7897 \
  "https://github.com" -o /dev/null -w "%{http_code}"

# ② 代理通了就用代理下载（-k 解决 SSL 握手问题）
curl -L -x http://127.0.0.1:7897 -k \
  "https://github.com/vercel-labs/agent-browser/releases/download/v0.31.1/agent-browser-win32-x64.exe" \
  -o "D:\\sofeware\\agent-browser\\agent-browser.exe" --max-time 300

# ③ 代理多次重试都不通，才用 ghfast.top 镜像（~25KB/s，12MB 需 8-10 分钟）
curl -L \
  "https://ghfast.top/https://github.com/vercel-labs/agent-browser/releases/download/v0.31.1/agent-browser-win32-x64.exe" \
  -o "D:\\sofeware\\agent-browser\\agent-browser.exe" --max-time 600
```

**curl 路径铁律**：用 Windows 原生路径 `"D:\\sofeware\\..."`，不用 MSYS `/d/sofeware/...`（后者在 curl `-o` 中不稳定）。

### 2. 续传（下载中断时）

```bash
curl -L -x http://127.0.0.1:7897 -k \
  "https://..." -o "D:\\sofeware\\agent-browser\\agent-browser.exe" \
  -C - --max-time 600
```

`-C -` 自动从断点续传。

### 3. 安装浏览器运行时

```bash
export HTTPS_PROXY=http://127.0.0.1:7897
"D:\\sofeware\\agent-browser\\agent-browser.exe" install
```

这会从 Google storage 下载 Chrome（~150MB），必须走代理。无代理时此步无法完成。

**代理下载 Chrome 经常超时**（Google Storage 在国内极慢）→ 用 npm 镜像手动下载：

```bash
# npmmirror 同步了 Chrome for Testing，国内 CDN 飞快
# 版本号要和 agent-browser 要求的匹配（看 install 输出）
curl -L "https://cdn.npmmirror.com/binaries/chrome-for-testing/<VERSION>/win64/chrome-win64.zip" \
  -o "D:\\sofeware\\cache\\chrome-win64.zip" --max-time 300

# 解压到 agent-browser 缓存目录
unzip "D:\\sofeware\\cache\\chrome-win64.zip" -d "D:\\sofeware\\cache\\agent-browser\\"
# 或直接设置 Chrome 路径跳过 install：
# export AGENT_BROWSER_EXECUTABLE_PATH=D:\\sofeware\\cache\\agent-browser\\chrome-win64\\chrome.exe
```

> npmmirror 版本列表：`https://registry.npmmirror.com/-/binary/chrome-for-testing/`（JSON API），找对应版本号。
> 验证：`ls "D:\\sofeware\\cache\\agent-browser\\chrome-win64\\chrome.exe"`

### 4. 验证与诊断

```bash
"D:\\sofeware\\agent-browser\\agent-browser.exe" --version
# 应输出: agent-browser 0.31.1

# 完整诊断（检查环境、Chrome、启动测试）
"D:\\sofeware\\agent-browser\\agent-browser.exe" doctor
# 重点关注: Chrome binary found? Launch test passed? CDN reachable?
```

### 5. 浏览器启动测试

```bash
# 用 Lightpanda 引擎测试（内置，无需额外安装）
"D:\\sofeware\\agent-browser\\agent-browser.exe" navigate "https://www.baidu.com" --engine lightpanda

# 用 Chrome 引擎测试（需先 install 成功）
"D:\\sofeware\\agent-browser\\agent-browser.exe" navigate "https://www.baidu.com" \
  --executable-path "D:\\sofeware\\cache\\agent-browser\\chrome-win64\\chrome.exe" \
  --args "--no-sandbox,--disable-gpu,--headless=new"
```

### Chrome 启动失败诊断

**症状**：`Chrome exited early (exit code: 0) without writing DevToolsActivePort`

已知但未解决的问题（2026-07-10 会话验证）：
- Chrome 150.0.7871.115 在 Windows 上通过 agent-browser 启动后立即退出
- 直接运行 `chrome.exe --version --no-sandbox` 输出乱码：`无法在单独的会话中打开`（Windows 会话隔离问题）
- `--no-sandbox`、`--disable-gpu`、`--headless=new` 均无效
- `agent-browser doctor` 的 Launch test 同样失败，但 CDN reachable 检查通过（1252ms, HTTP 200）
- agent-browser **daemon 会自动启动**（即使 install 未完全成功），可用 `ls ~/.agent-browser/` 查看 `default.pid`/`default.port`

**Lightpanda 引擎**：可以启动但**所有导航均超时**（包括 `about:blank`、百度等），即使设置了 `--proxy`。疑似 Windows 平台兼容性问题。

**当前结论**：agent-browser 在 Windows 上暂不可用。Chrome 的 Windows 会话隔离问题是根因。等待新版本修复。

## agent-browser 代理设置

agent-browser 支持两种代理方式：

```bash
# 方式1：环境变量（所有命令生效）
export HTTPS_PROXY=http://127.0.0.1:7897

# 方式2：--proxy 命令行参数（单次命令）
"D:\\sofeware\\agent-browser\\agent-browser.exe" open "https://www.baidu.com" --proxy "http://127.0.0.1:7897"
```

支持 `AGENT_BROWSER_PROXY`、`HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY` 环境变量。

## 代理/下载坑

| 问题 | 症状 | 解决 |
|------|------|------|
| 代理连 GitHub 443 报 SSL 错误 | `schannel: failed to receive handshake` | 加 `-k` 跳过证书验证 |
| 代理间歇性不通 | `Failed to connect to github.com:443 over proxy` | 先 `curl -x http://127.0.0.1:7897 https://github.com -o /dev/null -w "%{http_code}"` 验证，不通等几分钟重试 |
| ghfast.top 限速 | ~20-25KB/s | 设 `--max-time 600`，准备续传 |
| agent-browser install 卡住 | 从 Google storage 下载 Chrome 超时 | 用 npmmirror CDN 手动下载 zip + 解压（见步骤3） |
| MSYS 路径 curl -o 失败 | `No such file or directory` | 用 Windows 路径 `"D:\\..."` 替代 `/d/...` |
| ghfast.top 不支持 Google Storage | 14 字节响应（错误页面） | 无法中转 Google Storage URL；用 npmmirror 或代理直连 |

## 缓存重定向（C盘→D盘）

agent-browser 默认把浏览器运行时存在 `~/.agent-browser/`（即 `C:\Users\<user>\.agent-browser\`），Chrome ~150MB 会吃 C 盘。用 junction 重定向到 D 盘：

```bash
# 1. 确保目标目录不存在
rm -rf "$HOME/.agent-browser"

# 2. 创建 D 盘目标
mkdir -p "D:\\sofeware\\cache\\agent-browser"

# 3. 建 junction
cmd.exe /c 'mklink /J C:\Users\28672\.agent-browser D:\sofeware\cache\agent-browser'
```

之后 `agent-browser install` 下载的 Chrome 会实际存在 `D:\sofeware\cache\agent-browser\browsers\`。

## Hermes 配置

agent-browser 下载到 `D:\sofeware\agent-browser\` 后，需确保在 PATH 中或配置 `browser.engine`：

```yaml
# config.yaml
browser:
  engine: auto  # 默认，agent-browser 会自动找 Chrome/Lightpanda
```

Hermes 会在 `~/.agent-browser/browsers/` 下查找已安装的浏览器运行时。
