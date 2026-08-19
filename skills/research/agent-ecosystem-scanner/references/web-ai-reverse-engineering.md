# 网页 AI 服务逆向 API 接入指南

## 概述

国内多家 AI 服务（即梦/Seedance、Kimi、豆包、通义千问等）在网页端提供免费额度，但官方 API 需要企业认证或付费。通过抓取网页端请求，用 sessionid cookie 模拟调用，可以零成本接入。

## 通用模式

```
浏览器登录 → F12 抓 sessionid → 模拟网页端 HTTP 请求 → Python/任意语言调用
```

## 操作步骤

### 1. 获取 sessionid
- 浏览器登录目标网站
- F12 → Application/应用程序 → Cookies → 找到 `sessionid`
- 复制值

### 2. 抓取真实 API 请求
- F12 → Network/网络 → 清空记录
- 在网页上执行操作（生成图片、发送对话等）
- 过滤：搜索框输入域名关键词（如 `jimeng.jianying.com`）
- 找到 POST 类型的 XHR/Fetch 请求
- 右键 → 复制 → 复制为 cURL (bash)

### 3. 转换为 Python
拿到 cURL 命令后，提取：
- URL（端点）
- Headers（尤其 Cookie/Authorization）
- Body（请求参数格式）

直接用 `urllib.request` 或 `requests` 重放。

## 已知可用项目

### LLM-Red-Team 系列（部分已下架）
原仓库被字节跳动 DMCA 下架，但 fork 仍可找到：
- `kimi-free-api` — Moonshot Kimi
- `doubao-free-api` — 字节豆包
- `qwen-free-api` — 阿里通义
- `glm-free-api` — 智谱清言
- `jimeng-free-api` — 即梦/Seedance
- `step-free-api` — 阶跃星辰
- `deepseek-free-api` — DeepSeek

仍可访问的 fork：`Go-To-Sea/jimeng-free-api`（2⭐）

### Seedance 专用
- `SamurAIGPT/Seedance-2.5-API`（424⭐）— Python 封装，走 muapi.ai 付费网关
- `seedance-api/seedance-api`（34⭐）— 非官方客户端

## 即梦/Seedance 逆向要点

### 已验证信息
- 域名：`jimeng.jianying.com`
- 认证：`Cookie: sessionid=xxx`
- 有效端点：`/mweb/v1/aigc_draft/generate`（POST，需要正确参数）
- 用户信息端点：`/passport/user/info/`（返回"非法应用" error_code 22，说明有反爬）
- 每日免费额度：66 积分（66 次生成）

### 反爬措施
- `/passport/user/info/` 返回 `"非法应用"` — 说明校验了 app 来源
- 可能需要的额外 header：`x-api-version`, CSRF token, Origin/Referer 校验
- 参数格式严格，`"invalid parameter"` 说明需要从浏览器 Network 抓真实格式

### 参数发现技巧
如果直接猜参数不对（返回 "invalid parameter"），不要盲试。在 Network 标签里搜索域名过滤，看实际请求的 Payload，完整复制过来。

## 通用 Python 模板

```python
import urllib.request, json

sessionid = "你的sessionid"
headers = {
    "Cookie": f"sessionid={sessionid}",
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 ...",
    "Origin": "https://目标域名",
    "Referer": "https://目标域名/",
}

data = json.dumps({...}).encode()  # 从 cURL 复制
req = urllib.request.Request(url, data=data, headers=headers, method="POST")
with urllib.request.urlopen(req, timeout=120) as resp:
    result = json.loads(resp.read())
```

## Clash Verge 代理订阅问题

常见问题：Clash Verge 显示"套餐到期"但实际还有流量。
- 原因：订阅链接过期，不是流量用完
- 解决：去机场网站后台续期订阅，或在 Clash Verge 右键订阅 → 强制更新
- 如果订阅链接失效，联系机场客服获取新链接

## 参考脚本

已创建测试脚本：`D:/Hermes/scripts/jimeng_reverse_api.py`
- 支持 `quota`、`discover`、`capture`、`gen` 命令
- 当前端点参数需要从浏览器 Network 抓取后更新
