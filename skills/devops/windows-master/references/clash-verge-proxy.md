# Clash Verge 代理配置与 GitHub 加速

## 代理端口

Clash Verge ReV 默认端口：

| 端口 | 用途 |
|------|------|
| 7897 | HTTP 代理（主） |
| 7890 | HTTP 代理（备用） |
| 9090 | Web Dashboard |

用户使用的是魔戒机场订阅。代理默认在 `127.0.0.1:7897`。

## 快速验证代理是否可用

```bash
curl -s --connect-timeout 5 -x http://127.0.0.1:7897 "https://www.google.com" -o /dev/null -w "%{http_code}"
# 返回 302 或 200 = 通

curl -s --connect-timeout 5 -x http://127.0.0.1:7897 "https://github.com" -o /dev/null -w "%{http_code} %{time_total}s"
# 返回 200 且 < 1s = 正常
```

## 使用代理的命令

```bash
# 单次命令
curl -x http://127.0.0.1:7897 ...

# 当前终端会话
export https_proxy=http://127.0.0.1:7897
export http_proxy=http://127.0.0.1:7897
```

注意：Git Bash 终端 `export` 只对当前 `terminal()` 调用有效，不会跨调用持久化。使用 Python 下载时，用 urllib 的 ProxyHandler 或设置 `os.environ['https_proxy']`。

## Python 通过代理下载

```python
import urllib.request, ssl
proxy = urllib.request.ProxyHandler({'https': 'http://127.0.0.1:7897'})
opener = urllib.request.build_opener(proxy)
urllib.request.install_opener(opener)
# 后续 urllib.request.urlopen() 自动走代理
```

## GitHub 下载镜像（无代理时备用）

| 镜像 | 格式 |
|------|------|
| ghfast.top | `https://ghfast.top/https://github.com/...` |
| gh-proxy.com | `https://gh-proxy.com/https://github.com/...` |

### GitHub Release 下载模式

1. API 查最新版本（会被限流 403）：
   `https://api.github.com/repos/OWNER/REPO/releases/latest`

2. 发布页 HTML 解析（限流风险低）：
   `https://github.com/OWNER/REPO/releases/latest` → 重定向到具体版本 → 解析页面中的下载链接

3. 直接下载（不需要 API）：
   `https://github.com/OWNER/REPO/releases/download/vX.Y.Z/FILENAME.exe`

### Clash Verge ReV 下载

- 仓库：`clash-verge-rev/clash-verge-rev`
- 最新版本（2026-07）：v2.5.1
- Windows x64：`Clash.Verge_2.5.1_x64-setup.exe` (44.89MB)
- 下载速度：gh-proxy.com ~200KB/s，约 4 分钟

### 损坏/中断的下载

如果 ZIP 文件头正确但 Python zipfile 打不开，见 `references/zip-manual-extraction.md`。

## 代理 + GitHub Release 下载的 SSL 问题

代理下载 GitHub Release 文件时，偶发 SSL 握手失败：

```
curl: (35) schannel: failed to receive handshake, SSL/TLS connection failed
```

这是代理与 GitHub Release CDN 之间的证书链问题。**加 `-k` 跳过证书验证**：

```bash
curl -L -k -x http://127.0.0.1:7897 "https://github.com/..." -o "output.exe"
```

### 大文件下载 + 续传

代理下载 12MB+ 文件时可能超时，用 `-C -` 断点续传：

```bash
# 首次下载
curl -L -k -x http://127.0.0.1:7897 "URL" -o "output.exe" --max-time 600

# 中断后续传
curl -L -k -x http://127.0.0.1:7897 "URL" -o "output.exe" -C - --max-time 300
```

### 镜像 vs 代理选择

| 场景 | 方案 | 速度 |
|------|------|------|
| GitHub Release 大文件 | 代理 + `-k` + `-C -` | 快（>70KB/s） |
| GitHub Release 代理 SSL 失败 | ghfast.top 镜像 + 大超时 | 慢（~25KB/s） |
| 小文件（<1MB） | 优先 ghfast.top 镜像 | 够用 |

## npm 走代理注意事项

npm 默认不走系统代理，需单独配置：

```bash
# 方式1：环境变量（Git Bash）
export https_proxy=http://127.0.0.1:7897
npm install -g <package>

# 方式2：npm config
npm config set proxy http://127.0.0.1:7897
npm config set https-proxy http://127.0.0.1:7897

# 取消代理
npm config delete proxy
npm config delete https-proxy
```

**注意**：国内 npm 镜像（npmmirror.com）在大包下载时可能超时。如果走代理，确认 Clash Verge 代理实际运行中（`curl -x http://127.0.0.1:7897 https://registry.npmjs.org` 返回 200）。如果代理挂了，切回 npmmirror 直连。

**阿里云国内服务（百炼等）不能走代理**，会报 "fetch failed"。
