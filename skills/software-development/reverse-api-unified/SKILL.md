---
name: reverse-api-unified
description: 网页逆向API统一方案：即梦/DeepSeek/Kimi/豆包/通义等十几家.
triggers:
  - 逆向 API / 免费API
  - 即梦 / 豆包 / Kimi
  - cookie 转 OpenAI
  - 国产模型接入
---

# 网页逆向 API 统一方案

合并 chinese-llm-reverse-api + free-api-reverse + reverse-api + reverse-api-gateway + free-api-gateway + web-reverse-api。

## 已调通的服务

| 服务 | 类型 | 状态 |
|------|------|------|
| 即梦 | 图片/视频 | ✅ 调通 |
| DeepSeek | 对话 | ✅ API直连 |
| Kimi | 对话 | 待测 |
| 豆包 | 对话 | 需 msToken 反爬 |
| 通义千问 | 对话 | ✅ |
| 智谱 | 对话 | ✅ |
| 阶跃星辰 | 对话 | ✅ |

## 通用五步法

```
1. F12 → Application → Cookies → 找 sessionid/token
2. Network → 过滤域名 → 找 POST 请求
3. 右键 → 复制为 cURL
4. 转 Python requests 代码
5. 封装为 OpenAI 兼容接口
```

## 即梦专项（最成熟）

```python
# 签名：MD5("9e2c|{uri后7位}|7|5.8.0|{ts}||11ac")
# API：POST /mweb/v1/aigc_draft/generate
# 字段：draft_content + abilities + metrics_extra
```

脚本：`D:/Hermes/scripts/jimeng_api.py`

## 统一网关

```
任何 Agent → OpenAI 兼容接口 → 路由到对应国产模型
                               ├── 即梦（图片/视频）
                               ├── DeepSeek（对话）
                               ├── Kimi（对话）
                               └── ...
```

脚本：`D:/Hermes/scripts/free_api_router.py`

## 反爬对策

- 优先找官方 CLI（如即梦 CLI）
- Cookie 过期需重新抓取
- 请求头要完整复制（Device-Time/Sign/Sign-Ver）
- 频率控制避免触发风控
