---
name: chinese-llm-reverse-api
description: 国产大模型网页端逆向 API 模式：将网页 cookie 转 OpenAI 兼容接口，接入智能体。覆盖即梦/DeepSeek/Kimi/豆包/通义千问/智谱/阶跃星辰。
version: 1.0.0
triggers:
  - 网页转API
  - 逆向API
  - cookie转OpenAI
  - 国产大模型免费API
  - 即梦API
  - 豆包API
  - Kimi API
  - DeepSeek网页版
  - 通义千问免费
  - free-api
---

# 国产大模型网页端逆向 API

## 概述

国产大模型（即梦/DeepSeek/Kimi/豆包/通义千问/智谱/阶跃星辰）的网页版背后都有内部 API。通过抓取网页端 cookie + 内部接口地址，可以零成本调用这些模型，并封装成 OpenAI 兼容格式接入任何智能体。

## 核心原理

```
浏览器登录 → F12 抓 cookie → 发 HTTP 请求模拟网页端 → 返回结果
```

每个服务三步走：
1. 浏览器登录，F12 Application Cookies 复制对应 cookie
2. 找到网页端调用的内部 API 端点（从 Network 抓或查已有项目源码）
3. Python 发请求，处理 SSE 流式响应

## 已验证服务状态

### ✅ 即梦 (Jimeng) — 完全可用
- **端点**: POST `https://jimeng.jianying.com/mweb/v1/aigc_draft/generate`
- **Cookie**: `sessionid`
- **签名**: MD5(`9e2c|{uri后7位}|7|5.8.0|{timestamp}||11ac`)
- **必需参数**: `aid=513695`, `device_platform=web`, `Device-Time`, `Sign`, `Sign-Ver:1`
- **图片生成**: prompt 在 `draft_content.component_list[].abilities.generate.core_param` 中
- **视频生成**: 需指定 Seedance 模型 key（如 `seedance_2_0_fast`）
- **积分**: 每日赠送 66 积分，2K 分辨率消耗 3-53 积分，1K 消耗 1 积分
- **代码**: `D:/Hermes/scripts/jimeng_api.py`

### ⚠️ 即梦官方 CLI (Dreamina) — 更优方案
- **下载**: `curl -s https://jimeng.jianying.com/cli | bash`（Windows 版在 `dreamina_cli_beta/` 目录）
- **安装路径**: `D:/Hermes/dreamina.exe` (30MB)
- **登录**: `dreamina.exe login` → OAuth Device Flow → 浏览器扫码
- **限制**: 需要 VIP 会员才能使用（普通账号提示"没有使用权限"）
- **如果非 VIP**: 用上面的 Python 逆向脚本，功能完全一样

### ✅ DeepSeek — 端点已定位
- **端点**: POST `https://chat.deepseek.com/api/v0/chat/completions`
- **Cookie**: `userToken`
- **格式**: 标准 OpenAI 格式 `{messages: [...], model: "deepseek-chat", stream: false}`
- **注意**: 无签名/反爬机制，最简单

### ⚠️ 豆包 (Doubao) — 端点已定位，反爬待解
- **端点**: POST `https://www.doubao.com/chat/completion` (新版)
- **旧端点**（已废弃）: `/samantha/chat/completion`
- **Cookie**: `sessionid` + `sessionid_ss`（需完整 cookie 链）
- **反爬**: `msToken` 和 `a_bogus` 由浏览器 JS 动态生成，每次请求不同
- **请求格式**: 包含 `client_meta`, `content_block[].block_type:10000`, `option` 等复杂结构
- **状态**: 接口调通但被 rate limit，需解决 msToken 生成

### ⚠️ Kimi — 接口流程已明确
- **流程**: POST `/api/chat` 创建会话 → POST `/api/chat/{id}/completion/stream` 发消息 → DELETE 清理
- **Cookie**: 新版用 `kimi-auth` (JWT)，旧版用 `refreshToken`
- **状态**: 401 需要完整 cookie 链

## 通用反爬机制

| 服务 | 反爬等级 | 机制 |
|------|---------|------|
| DeepSeek | ⭐ 低 | 仅 cookie |
| 即梦 | ⭐⭐ 中 | MD5 签名 + cookie |
| Kimi | ⭐⭐⭐ 中高 | JWT + 完整 cookie 链 |
| 豆包 | ⭐⭐⭐⭐ 高 | msToken + a_bogus 动态生成 |

## Free API Router 网关

统一网关脚本: `D:/Hermes/scripts/free_api_router.py`

```
python free_api_router.py --port 8800
# OpenAI 兼容端点: http://localhost:8800/v1
# 模型列表: GET /v1/models
# 对话: POST /v1/chat/completions
# 绘图: POST /v1/images/generations
```

支持自动检测模型名路由到对应服务，cookie 从环境变量读取。

## 成熟项目的教训

- **LLM-Red-Team 系列**（deepseek/kimi/doubao/qwen/glm/step/hailuo free-api）全部被大厂 DMCA 下架
- **活跃 fork**: `xiaoY233/Kimi-Free-API` (56⭐), `Bitsea1/doubao-free-api` (187⭐), `zhizinan1997/jimeng-free-api-all` (413⭐)
- **结论**: 自己写 Python 脚本比依赖第三方 Docker 镜像更稳定

## Loopy — Agent 工作流闭环

- **仓库**: `Forward-Future/loopy` (2,357⭐)
- **目录**: https://signals.forwardfuture.com/loop-library/
- **概念**: 把一次性提示词变成带反馈循环的可复用工作流
- **短视频相关**: 目录中无专门的短视频闭环，但 YouTube 缩略图迭代循环可参考

## 参考资料

- `references/jimeng-api-reverse-detail.md` — 即梦 API 完整逆向细节
- `references/doubao-new-format.md` — 豆包新版请求格式
