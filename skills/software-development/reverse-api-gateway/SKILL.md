---
name: reverse-api-gateway
description: 国产大模型网页端→OpenAI API 统一网关：cookie 逆向、签名计算、SSE 解析。覆盖即梦/豆包/DeepSeek/Kimi/通义千问/智谱/阶跃星辰。
triggers:
  - 网页转API
  - 逆向API
  - cookie转OpenAI
  - 免费API
  - 豆包API
  - 即梦API
  - deepseek网页API
  - kimi网页API
  - 大模型白嫖
  - 国产模型网关
  - free-api
  - 抓包转API
---

# 逆向 API 网关 — 国产大模型统一 OpenAI 接口

## 概述

把国内大模型网页端的内部 API 通过 cookie 逆向转成 OpenAI 兼容格式。
一个文件 `free_api_router.py` 跑起来就是本地网关，任何 OpenAI 兼容客户端都能直连。

## 核心原理

三步走：
1. 浏览器 F12 → Application → Cookies → 复制对应 cookie
2. 抓网页端发消息时的 Network 请求，拿到端点 URL 和请求体格式
3. Python `urllib` 模拟同样请求，cookie 鉴权

## 已实现服务

| 服务 | 类型 | cookie | 端点 | 状态 |
|------|------|--------|------|------|
| 即梦 | 图像/视频 | sessionid | /mweb/v1/aigc_draft/generate | ✅ 完整 |
| 豆包 | 对话 | sessionid_ss | /samantha/chat/completion | ✅ 完整 |
| DeepSeek | 对话 | aws-waf-token + localStorage | /api/v0/chat/completions | ❌ 认证变更，需 localStorage |
| Kimi | 对话 | refreshToken (JWT) | /api/chat/{id}/completion/stream | ⏳ JWT 过期，需重新登录 |
| 通义千问 | 对话 | login_tongyi_ticket | 待抓包 | ⏳ 待适配 |
| 智谱 | 对话 | chatglm_refresh_token | 待抓包 | ⏳ 待适配 |
| 阶跃星辰 | 对话 | sessionid | 待抓包 | ⏳ 待适配 |

## 即梦 (jimeng) 特别注意

即梦有**官方 CLI 工具** `dreamina`，优先使用官方工具而非逆向：
```bash
curl -s https://jimeng.jianying.com/cli | bash
```
CLI 支持 OAuth 登录、文生图、图生图、Seedance 视频生成、4K 分辨率。
**但是 CLI 仅限 VIP 会员使用**，普通用户仍需逆向方案。

逆向方案在 `D:/Hermes/scripts/jimeng_api.py`：
- 签名算法：MD5(`9e2c|{uri后7位}|7|5.8.0|{timestamp}||11ac`)
- 公共请求头：Appid, Appvr, Pf, Device-Time, Sign, Sign-Ver
- 公共查询参数：aid, device_platform, region, webId
- Cookie 格式：sessionid + sid_guard(URL编码时间戳) + uid_tt
- 图片生成响应：status=20/42/45处理中 → 21/50完成 → 30失败
- 轮询端点：/mweb/v1/get_history_by_ids

## 豆包 (doubao) 端点详情

- 端点：POST `/samantha/chat/completion?aid=497858&device_platform=web`
- Cookie：`sessionid_ss`
- 响应：SSE 流 (`text/event-stream`)，解析 `data:` 行
- 请求体关键字段：messages, completion_option, section_id, local_conversation_id
- 额外头部：`agw-js-conv: str, str`

## 使用方法

### 1. 启动网关
```bash
set DOUBAO_SESSIONID=你的cookie
python D:/Hermes/scripts/free_api_router.py --port 8800
```

### 2. 调用
```bash
curl http://localhost:8800/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"doubao-lite","messages":[{"role":"user","content":"你好"}]}'
```

### 3. 接入 Hermes config.yaml
```yaml
custom_providers:
  free-router:
    base_url: http://localhost:8800/v1
    api_key: dummy
    models:
      - doubao-lite
      - jimeng-image-4.5
```

## 通用抓包流程（适配新服务）

1. 登录目标网站，F12 → Network
2. 发一句话，找到 POST 类型的 XHR/Fetch 请求
3. 右键 → 复制为 cURL (bash)
4. 从 cURL 中提取：URL、Headers、Request Body
5. 从 Application → Cookies 找到鉴权 cookie 名
6. 在 `free_api_router.py` 的 SERVICES 字典中加入配置
7. 添加对应的 `_xxx_chat()` 处理方法

## 踩坑记录

- **DeepSeek 认证变更 (2026.7)**：WAF 从华为 HWWAFSESID 迁移到 AWS WAF (aws-waf-token)。API 端点 `/api/v0/chat/completions` 不再只依赖 cookie——认证信息可能存储在 localStorage 中。仅用 cookie 请求会返回 SPA HTML 而非 JSON。旧的三件套 (HWWAFSESTIME + HWWAFSESID + ds_session_id) 已失效。
- **代理使用**：所有请求需走本地代理 `http://127.0.0.1:7897`（Clash Verge 魔戒订阅）。curl 加 `-x http://127.0.0.1:7897`，Python 用 `urllib.request.ProxyHandler({'https': 'http://127.0.0.1:7897'})`。

- **即梦积分不足**：2K 分辨率消耗 53 积分，1K 只消耗 1 积分。报错 `ret:1006` = 积分不足，降级到 1K 重试
- **即梦签名**：uri 取最后 7 个字符参与 MD5，不是完整路径
- **即梦响应路径**：`resp.data.aigc_data` 不是 `resp.aigc_data`
- **豆包 SSE 解析**：响应是 Server-Sent Events 格式，每行 `data:{...}`，需要拼接 `event==message` 的 content
- **豆包 cookie**：实际鉴权用的是 `sessionid_ss`，不是 `session_id`

## 相关文件

- `D:/Hermes/scripts/free_api_router.py` — 统一网关主程序
- `D:/Hermes/scripts/jimeng_api.py` — 即梦独立脚本（图像/视频）
- `D:/Hermes/dreamina.exe` — 即梦官方 CLI（VIP 专用）
- `references/doubao-endpoint-details.md` — 豆包端点完整请求格式
