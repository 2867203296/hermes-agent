# GitHub 下载：API 限流时的 HTML 回退

## 问题

通过镜像访问 GitHub Releases API 时，频繁遇到 403 rate limit：
- `ghfast.top/https://api.github.com/repos/.../releases/latest` → 403
- `gh-proxy.com/https://api.github.com/repos/.../releases/latest` → 403

但 HTML 发布页面不走 API 限流，仍然可以访问。

## 解决方案：HTML 页面抓取下载链接

```python
import urllib.request, ssl, re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# 访问发布页 HTML（不是 API！）
url = "https://ghfast.top/https://github.com/{owner}/{repo}/releases/latest"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
    html = resp.read().decode(errors='replace')
    # 从 HTML 中提取下载链接
    links = re.findall(r'/releases/download/[^"]+\.(exe|zip|msi|dmg|AppImage)', html)
    # 实际文件名也在同一模式中
    files = re.findall(r'/releases/download/([^"]+)', html)
    for f in set(files):
        print(f)
```

## 下载速度实测

| 镜像 | 44MB exe | 适用场景 |
|------|---------|---------|
| ghfast.top | ~30分钟+ | 小文件 (<10MB) 可用 |
| gh-proxy.com | 待测 | 可能更快 |

大文件建议后台下载 + notify_on_complete，不阻塞主流程。

## 完整流程

1. HTML 页面找最新版本号和文件名
2. 构造下载 URL：`https://{mirror}/https://github.com/{owner}/{repo}/releases/download/{tag}/{filename}`
3. 后台下载：`curl -L -o "本地路径" "下载URL"` + `background=true` + `notify_on_complete=true`
