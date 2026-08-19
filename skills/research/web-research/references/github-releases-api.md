# GitHub Releases API — 查工具更新日志

## 场景

工具升级后，快速拉取官方 release notes 看新增了什么。`web_search` 不可用时，用 GitHub Releases API 直接抓 JSON。

## API 端点

```
GET https://api.github.com/repos/{owner}/{repo}/releases?per_page=N
```

参数：
- `per_page` — 每次返回数量（最大 100）
- 无需认证即可调用（60次/小时限制，够用）

## 使用模式

### 基础：拉取最新 release notes

```python
import json, urllib.request

url = "https://api.github.com/repos/NousResearch/hermes-agent/releases?per_page=1"
req = urllib.request.Request(url, headers={"User-Agent": "Hermes-Agent"})
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read())
    release = data[0]
    print(f"{release['tag_name']}: {release['name']}")
    print(release['body'][:2000])  # 先预览前2000字符
```

### 进阶：分段读取超长 body

Release notes 可能上万字符，`execute_code` 也有输出上限。分两段拉取：

```python
body = release['body']
chunk_size = 8000
print(body[:chunk_size])       # 第一段
# 若被截断，再发一次从 offset 开始
print(body[chunk_size:chunk_size*2])  # 第二段
```

或者直接在同一个 `execute_code` 中处理完，不用两次工具调用：

```python
# 把完整 body 分批输出，每次 4000 字符
for i in range(0, len(body), 4000):
    print(body[i:i+4000])
    print("---")
```

## 返回字段

```json
{
  "tag_name": "v2026.7.1",
  "name": "Hermes Agent v0.18.0 (2026.7.1)",
  "body": "完整的 markdown 格式 changelog...",
  "published_at": "2026-07-01T...",
  "html_url": "https://github.com/.../releases/tag/v2026.7.1"
}
```

关键字段：`tag_name`（版本号）、`name`（标题）、`body`（markdown changelog）

## 注意事项

- GitHub API 国内直连可用，不需要走 ghfast.top 中转
- `User-Agent` 头必须有，不然 403
- `body` 字段可能包含 markdown 表格，用文字描述转述给用户而非原样输出
- release notes 中提到的 PR 号可以在 GitHub 搜索 `owner/repo/pull/N` 看详情
