---
name: reverse-api
description: "网页端 AI 服务逆向为免费 API：通过抓取 cookie/sessionid 模拟网页请求，转为 OpenAI 兼容接口。覆盖即梦/豆包/Kimi/通义等国产大模型。"
triggers:
  - 逆向API
  - 免费API
  - 网页转API
  - cookie转API
  - sessionid
  - 白嫖大模型
  - 即梦API
  - jimeng
  - seedance
  - LLM-Red-Team
  - free-api
  - OpenAI协议转换
---

# 网页端 AI 逆向为免费 API

## 概述

国产大模型（即梦/豆包/Kimi/通义/智谱等）的网页端本身就是通过内部 API 运作的。原理极简：从浏览器抓出网页端调用的接口 → 拿 cookie/sessionid 模拟同样的请求 → 封装成 OpenAI 兼容格式。

LLM-Red-Team 组织把这条路子做成了一个系列（free-api），覆盖十多个国产大模型，都是同一个套路。

## 核心原理

```
用户登录网页 → 浏览器存 sessionid cookie
       ↓
F12 Network 抓包 → 看到内部 API 请求格式
       ↓
Python 发同样的请求 + 同样的 cookie → 白嫖每日免费额度
       ↓
套一层 OpenAI 兼容壳 → 接入任何支持 OpenAI API 的工具
```

## 通用抓包步骤（适用任何网页 AI）

1. 打开目标网站登录（如 `jimeng.jianying.com`）
2. F12 → **应用程序/Application** 标签（中文 Edge：标签栏 >> 展开 → 应用程序）
3. 左侧 Cookies → 点目标域名 → 复制 `sessionid` 的值
4. F12 → **网络/Network** 标签 → 清空 → 在网页上操作（如点"生成"）
5. 找到 XHR/Fetch 请求 → 右键 → 复制 → 复制为 cURL
6. 把 cURL 转成 Python requests 代码（用 `curlconverter.com` 或人工翻译）

## 已覆盖的服务

LLM-Red-Team 系列（均被 GitHub 下架，但原理永恒）：

| 服务 | 凭证 | 免费额度 |
|------|------|----------|
| 即梦 Jimeng | sessionid | 66积分/天 |
| 豆包 Doubao | sessionid | 免费额度 |
| Kimi | sessionid | 免费额度 |
| 通义千问 Qwen | sessionid | 免费额度 |
| 智谱 GLM | sessionid | 免费额度 |
| 阶跃星辰 Step | sessionid | 免费额度 |
| DeepSeek | sessionid | 免费额度 |
| 海螺 Hailuo | sessionid | 免费额度 |

## 即梦/Seedance 实战

脚本：`scripts/jimeng_reverse_api.py`

```bash
# 查看剩余积分
python jimeng_reverse_api.py "你的sessionid" quota

# 探索真实API端点
python jimeng_reverse_api.py "你的sessionid" discover

# 生成图片
python jimeng_reverse_api.py "你的sessionid" gen "一只熊猫"

# 打印抓包指南
python jimeng_reverse_api.py "你的sessionid" capture
```

### 关键发现

- 即梦每日送 66 积分，可生成 66 次图片或视频
- 视频生成走 Seedance 内核（字节自研）
- API 端点路径随版本更新可能变化，用 `discover` 模式重探
- `capture` 模式会打印详细抓包步骤，适合用户手动抓到真实请求后贴给你转换

### 接入 Hermes 的路径

1. 拿到 sessionid → 跑通 `jimeng_reverse_api.py`
2. 可选：包装成本地 HTTP 服务（仿 OpenAI `/v1/images/generations` 格式）
3. Hermes 通过 terminal 工具直接调 Python 脚本，或走 MCP gateway

## 注意事项

- 逆向 API 不稳定，官方随时改接口
- 仅限自用，禁止对外提供服务
- sessionid 有时效性，过期需重新登录抓取
- GitHub 上的 free-api 仓库经常被 DMCA 下架，但原理不变
- 商业用途走官方 API（火山引擎/阿里云等）
