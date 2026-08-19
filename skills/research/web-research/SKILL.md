---
name: web-research
description: "从国内网络环境搜集信息：GitHub Trending、Hacker News、AI资讯等。web_search不可用时的回退方案。"
triggers:
  - 查GitHub Trending/当日热点
  - 搜技术新闻/AI行业动态
  - web_search工具不可用需要回退
  - HN/Reddit/各类API数据抓取
---
# Web Research（国内网络环境）

## 概述

当 `web_search` 工具不可用时，用 `terminal` + `curl` 或 `execute_code` + `urllib` 直接从 API 抓数据。本技能记录已验证可用的数据源和抓取模式。

## 数据源可用性（国内网络实测）

| 数据源 | 状态 | 备注 |
|--------|------|------|
| Hacker News Firebase API | ✅ 可用 | `hacker-news.firebaseio.com/v0/` |
| GitHub Search API | ✅ 可用 | `api.github.com/search/repositories` |
| GitHub 网页直连 | ❌ 超时 | 被墙 |
| ghfast.top 代理 | ⚠️ 部分可用 | 文件下载可通(慢)，网页浏览触发 Cloudflare WAF 403 |
| gh-proxy.com 代理 | ❌ 403 | 触发 Cloudflare WAF |
| GitHub Releases 下载 | ⚠️ 慢 | ghfast.top 中转限速 ~50KB/s：7MB 约 2-3 分钟，12MB 约 4-5 分钟，curl 设 `--max-time 600` |
| GitHub Releases API（JSON） | ✅ 可用 | `api.github.com/repos/{owner}/{repo}/releases`，查 changelog 用 |
| OSSInsight API | ❌ 404 | 路径可能已变更 |
| Reddit JSON API | ❌ 超时 | 被墙 |
| npmmirror (阿里云 CDN) | ✅ 可用 | Chrome for Testing、npm 包等 |

## 使用模式

### 模式 1：terminal + curl（简单请求）

```bash
# HN 头条 ID 列表
curl -s "https://hacker-news.firebaseio.com/v0/topstories.json"

# 单条 HN 内容
curl -s "https://hacker-news.firebaseio.com/v0/item/<ID>.json"
```

### 模式 2：execute_code + urllib（批量请求 + 解析）

当需要批量拉取和解析时，用 `execute_code` 写 Python：

```python
import json, urllib.request, ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE  # 国内网络有时需要

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
        return json.loads(resp.read())

# HN 热点
top_ids = fetch("https://hacker-news.firebaseio.com/v0/topstories.json")[:15]
for sid in top_ids:
    story = fetch(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
    print(f"[{story['score']}pts] {story['title']}")
```

### 模式 3：GitHub Trending 替代方案

GitHub Trending 页面被墙，用 **GitHub Search API** 代替：

```python
# 最近3天创建的热门仓库
url = "https://api.github.com/search/repositories?q=created:>2026-06-28&sort=stars&order=desc&per_page=10"
result = fetch(url)
for repo in result["items"]:
    print(f"github.com/{repo['full_name']}  ⭐{repo['stargazers_count']}")
```

### 模式 4：HN AI 话题筛选

从 HN 头条中按关键词筛选 AI 相关内容：

```python
ai_keywords = ["ai ", "llm", "gpt", "model", "neural", "deep", "agent",
               "openai", "claude", "gemini", "training", "inference", "reasoning"]
for sid in top_ids:
    story = fetch(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
    if story and any(kw in story.get("title","").lower() for kw in ai_keywords):
        print(f"[{story['score']}pts] {story['title']}")
```

### 模式 5：查工具/库更新日志（GitHub Releases API）

工具升级后想知道新增了什么功能。详见 `references/github-releases-api.md`。

```python
import json, urllib.request

url = "https://api.github.com/repos/{owner}/{repo}/releases?per_page=1"
req = urllib.request.Request(url, headers={"User-Agent": "Hermes-Agent"})
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read())
    release = data[0]
    body = release['body']
    # 超长 body 分段输出，避免 execute_code 截断
    for i in range(0, len(body), 4000):
        print(body[i:i+4000])
```

## 可用 API 速查

### Hacker News
```
基础URL: https://hacker-news.firebaseio.com/v0/
端点:
  /topstories.json      — 头条 ID 列表
  /newstories.json      — 最新 ID 列表
  /item/{id}.json       — 单条内容（title, url, score, descendants）
```

### GitHub Search API
```
基础URL: https://api.github.com/search/repositories
参数:
  q=<query>             — 搜索条件
  sort=stars            — 按星排序
  order=desc            — 降序
  per_page=10           — 每页数量
示例:
  ?q=ai+machine+learning+created:>2026-06-28&sort=stars&order=desc
```

## 注意事项

- `ssl.CERT_NONE` 是绕过国内证书问题的必要设置，仅用于只读数据抓取
- GitHub API 无认证限制 60次/小时，够用
- HN Firebase API 无频率限制，随便打
- 不要在单个 `execute_code` 里发太多请求（超时 5 分钟）
- 批量请求时优先 `execute_code`（一次调用完成），避免多次 `terminal` 往返

## 坑：GitHub API 突发限速（burst rate limit）

声明 60次/小时，但短时间内 25-30 次请求就会触发 `HTTP Error 403: rate limit exceeded`。GitHub 对 search API 有额外的突发限制，比普通 API 更严格。

**症状**：`urllib.error.HTTPError: HTTP Error 403: rate limit exceeded`

**解决**：
1. **优先排序查询**：把最重要的查询放在前面（agent/AI/mcp），次要的放后面
2. **不要重试**：限速后重试只会延长等待时间，立即停止该轮搜索
3. **分散到多个 execute_code 调用**：每个调用最多 8-10 个 API 请求，跨 2-3 个调用分批
4. **用 HN 作为回退**：GitHub 限速后转向 HN Algolia 搜索（无频率限制）
5. **缓存结果**：同一会话内不重复查询相同关键词

**批量搜索时的安全请求数**：
- 单个 `execute_code`：最多 8 个 search API + 5 个 repo info API = 13 个
- 如果要做 20+ 维度的扫描，分 2-3 次 `execute_code` 调用

### 模式 6：外部项目学习合成（不安装，提炼设计）


### 模式 7：多源并行大扫荡（全维度趋势扫描）

完整的多源并行扫描流程，覆盖 HN + GitHub + arXiv + 网页，单次会话产出 14 趋势 50+ 项目。详见 `references/multi-source-sweep-pattern.md`。

核心编排：第1轮并行 HN头条 + GitHub主维度 + URL深挖 → 第2轮 GitHub补充 + HN历史 + README深读 → 第3轮写文档更新技能。

用户偏好：发现外部项目后优先提炼设计思路融入现有体系，而非安装新工具。
流程：读 README → 提取核心设计（1-2 句）→ 对比现有系统找差距 → 补短板。

- `references/external-project-synthesis-2026-07-16.md`（deja-vu 与 agent-memory-engine 学习笔记）
- `references/multi-source-sweep-pattern.md` — 多源并行大扫荡模式：3轮编排、25维搜索、关键词库（2026-07-30 实战验证）

## 坑：GitHub API `sort=stars` 被刷星农场污染

模式 3 的 `created:>date&sort=stars&order=desc` 查询在近期仓库中大量返回刷星号（游戏外挂、僵尸粉工具、Telegram 频道管理器等），真正的热门仓库被淹没。GitHub Search API 不做反垃圾过滤。

**特征识别**：
- 语言为 HTML（刷星号常用模板页面）
## 坑：GitHub API `sort=stars` 被刷星农场污染

模式 3 的 `created:>date&sort=stars&order=desc` 查询在近期仓库中大量返回刷星号（游戏外挂、僵尸粉工具、Telegram 频道管理器等），真正的热门仓库被淹没。GitHub Search API 不做反垃圾过滤。

**解决**：
1. **优先用 HN 头条**（模式 2）作为热点来源——HN 社区投票天然过滤垃圾
2. 如果必须用 GitHub API，加过滤条件：`q=topic:ai created:>date` 按主题限定
3. 结合 HN 评论（`/item/{id}.json` 的 `kids` 字段）获取深度解读，比只看标题更有价值
4. HN 评论中包含社区验证和竞品对比，是判断热点是否值得跟进的关键信号

### 刷星号识别规则

从 2026-07-02 扫描中总结的快速过滤规则：
- **HTML 语言 + 奇怪名称**（含数字后缀、年份标签如 "2026"、随机字符串）= 极高概率刷星号
- **stars < 500 的 HTML 仓库** 直接跳过，除非 topic 或描述高度相关
- **有效信号特征**：Python/TypeScript/Rust/Go 语言、知名组织、MIT/Apache 许可证、有文档站点

### GitHub API 时间查询格式

```
created:>2026-06-28    # 最近 N 天
created:2026-06-25..2026-07-02  # 日期范围
```

### HN 搜索 API（补充 topstories 之外）

HN 搜索走 Algolia，不是 Firebase：
```
https://hn.algolia.com/api/v1/search?query=<关键词>&tags=story&hitsPerPage=10
```

时间过滤（搜最近 7 天）：
```
https://hn.algolia.com/api/v1/search?query=<关键词>&tags=story&hitsPerPage=10&numericFilters=points>30,created_at_i>1752681600
```

注意：Algolia 索引有延迟，不适合搜"今天"的内容。topstories + 客户端过滤更实时。search API 适合回溯历史热帖（如搜"agent deleted database"找到860分的老帖）。

⚠️ **Algolia objectID ≠ Firebase item ID。** Algolia 返回的 `objectID` 是搜索索引的内部 ID，不能用它去 Firebase `/item/{objectID}.json` 查评论。正确的做法是直接读 Algolia 返回的 `story_id` 字段，或者从 `url` 字段提取帖子路径再去 HN 网页找。

### 批量搜索模式（execute_code 单次调用）

当需要多维搜索时，在同一个 `execute_code` 中串联多个查询：

```python
queries = [
    ("topic:agent topic:ai", "stars"),      # 按主题限定
    ("mcp browser automation", "stars"),     # 特定技术栈
    ("computer-use agent", "stars"),         # 具体方向
]
for q, sort in queries:
    url = f"https://api.github.com/search/repositories?q={q}+created:>2026-06-25&sort={sort}&order=desc&per_page=8"
    # ... 解析结果
```

## 坑：中文国内新闻源全部不可用（2026-08 验证）

百度、央视、澎湃、36氪、头条等国内新闻网站通过 `curl`/`urllib` 均无法抓取内容（反爬、JS渲染、编码问题）。详见 `references/chinese-domestic-news-sources.md`。

**当前可用方案**：GitHub/HN 国际趋势 + Chrome MCP 浏览器（如果MCP可用）。如果都不可用，如实告知用户当前网络限制。

## 坑：HN Algolia 查询包含空格需 URL 编码

`urllib.request.Request` 不会自动编码 URL 中的空格。查询如 "edge computing" 会报错 `URL can't contain control characters`。

**解决**：用 `urllib.parse.quote()` 编码查询词：
```python
import urllib.parse
kw = "edge computing"
encoded = urllib.parse.quote(kw)
url = f"https://hn.algolia.com/api/v1/search?query={encoded}&tags=story&hitsPerPage=3"
```

## 坑：GitHub Releases 下载国内超时

GitHub Search API 可用，但 Releases 文件下载（如 cua-driver、Chrome 扩展）常超时。

**解决**：
1. **ghfast.top 中转**：`https://ghfast.top/https://github.com/<owner>/<repo>/releases/download/...`
2. 限速 ~50KB/s：7MB 约 2-3 分钟，12MB 约 4-5 分钟。curl 设 `--connect-timeout 30 --max-time 600`
3. **Windows git-bash 路径**：curl 的 `-o` 用 Windows 原生路径 `"D:\\path\\file"`，不用 MSYS `/d/path/file`（后者偶发 No such file 即使 mkdir -p 成功）
4. 建议后台下载 + notify_on_complete，不阻塞主流程
5. npm 包用 `--registry https://registry.npmmirror.com` 避免 GitHub 依赖
6. **ghfast.top 不支持 Google Storage URL**（`storage.googleapis.com` 返回 14 字节错误页面），Chrome/Chromium 等二进制文件用 npmmirror（见下方新坑）

### 坑：Chrome for Testing 国内下载

Google Storage (`storage.googleapis.com`) 在国内无法直接访问，即使用代理也频繁超时。npmmirror（阿里云 CDN）同步了 Chrome for Testing：

```bash
# 版本列表（JSON API）
curl -s "https://registry.npmmirror.com/-/binary/chrome-for-testing/"

# 下载 Windows 版
VERSION=150.0.7871.115
curl -L "https://cdn.npmmirror.com/binaries/chrome-for-testing/$VERSION/win64/chrome-win64.zip" \
  -o chrome-win64.zip  # ~186MB，国内 CDN 约 5-7 分钟
```

版本号要和 agent-browser 要求的匹配（看 `agent-browser install` 输出或 `agent-browser doctor` 诊断）。

### 子坑：Releases API 走镜像被限流 403

GitHub Releases **API**（`/releases/latest` 或 `/releases?per_page=`）通过镜像访问时频繁 403（rate limit），但发布页 **HTML** 不受限。

**解决**：抓 HTML 页面用正则提取下载链接，不走 API。详见 `references/github-download-fallback.md`。

**代码过滤模板**（嵌入 execute_code 中）：
```python
def is_spam(repo):
    \"\"\"识别刷星号仓库\"\"\"
    lang = repo.get(\"language\") or \"\"
    name = repo.get(\"full_name\", \"\")
    desc = (repo.get(\"description\") or \"\").lower()
    stars = repo.get(\"stargazers_count\", 0)

    # HTML 语言 + 低星 = 几乎必是刷星号
    if lang == \"HTML\" and stars < 500:
        return True

    # 名称为奇怪格式（数字后缀、2026标签）
    suspicious = [\"2026\", \"-ui\", \"-commits\", \"-sudo\", \"-vanguard\"]
    if any(s in name.lower() for s in suspicious) and stars < 200:
        return True

    # 营销词描述
    buzzwords = [\"top \", \"best \", \"ultimate \", \"#1 \", \"2026\"]
    if any(b in desc for b in buzzwords) and stars < 200:
        return True

    return False

# 使用：遍历结果时过滤
for repo in result[\"items\"]:
    if not is_spam(repo):
        print(f\"⭐{repo['stargazers_count']} | {repo['full_name']}\")
```
