---
name: free-api-reverse
description: 网页端 AI 服务逆向为免费 API：通过抓取网页内部接口，将即梦/豆包/Kimi 等国产 AI 服务转为 OpenAI 兼容 API，零成本接入 Agent
triggers:
  - 逆向网页 API
  - 免费调用 AI 服务
  - 即梦/Seedance/Jimeng API
  - 网页转 API / cookie 转 API
  - LLM-Red-Team free-api 模式
  - 白嫖国产大模型 API
---

# 网页 AI 服务逆向 API

## 概述

国产 AI 服务（即梦、豆包、Kimi、通义千问等）的网页端本身就是通过内部 API 驱动的。
通过抓取浏览器中的 sessionid cookie 和内部 API 端点，可以用纯 Python 脚本模拟这些请求，
零成本接入 Agent 工作流。

## 核心原理

所有国产 AI 平台的网页版都遵循同一模式：

1. 用户在网页端登录 → 获得 sessionid cookie
2. 网页 SPA 通过内部 API 生成内容（图片/视频/对话）
3. 内部 API 用 cookie + 签名鉴权
4. 逆向脚本模拟同样的请求 → 获得免费 API

## 通用逆向流程

### 步骤 1: 获取 sessionid
- 浏览器打开目标网站登录
- F12 → 应用程序 → Cookies → 复制 sessionid 值

### 步骤 2: 抓取真实 API 端点
- F12 → Network → 清空 → 在网页上执行操作（生成图片/视频/对话）
- 找到 POST 请求 → 查看 Payload 和 Headers

### 步骤 3: 分析签名机制
- 查看请求头中的 Sign/Device-Time/Sign-Ver 等字段
- 从 JS 源码中找到签名算法（通常在 main bundle 中）
- 签名通常是 MD5/SHA256 的固定格式拼接

### 步骤 4: 写 Python 模拟
- 用 urllib/httpx 发送相同请求
- 处理轮询（图片/视频生成是异步的，需轮询结果）

## 即梦/Seedance 已实现

### 关键端点
| 端点 | 方法 | 用途 |
|------|------|------|
| `/mweb/v1/aigc_draft/generate` | POST | 生成图片/视频 |
| `/mweb/v1/get_history_by_ids` | POST | 轮询结果 |
| `/commerce/v1/benefits/user_credit` | POST | 查询积分 |

### 签名算法
```
Sign = MD5("9e2c|{uri最后7字符}|{platform}|{version}|{timestamp}||11ac")
platform = "7", version = "5.8.0"
```

### 公共查询参数（所有请求必须带）
```
aid=513695&device_platform=web&region=CN&webId={随机ID}
```

### 必须的请求头
```
Appid: 513695
Appvr: 5.8.0
Pf: 7
Device-Time: {unix秒}
Sign: {MD5签名}
Sign-Ver: 1
Cookie: sessionid=xxx; sid_guard=xxx%7C{ts}%7C...; ...
```

### 图片生成请求体结构
```json
{
  "extend": {"root_model": "high_aes_general_v40l"},
  "submit_id": "uuid",
  "metrics_extra": "{...}",
  "draft_content": "{\"type\":\"draft\",\"component_list\":[{\"type\":\"image_base_component\",\"abilities\":{\"generate\":{\"core_param\":{\"model\":\"...\",\"prompt\":\"...\",\"image_ratio\":8,\"large_image_info\":{...}}}}}]}",
  "http_common_info": {"aid": 513695}
}
```

注意：`draft_content` 和 `metrics_extra` 都是 JSON 字符串（二次序列化）。

### 响应解析
```json
{
  "ret": "0",
  "data": {
    "aigc_data": {
      "history_record_id": "xxx",
      "status": 20,
      "task": {"history_id": "xxx"}
    }
  }
}
```
- 状态码: 20/42/45=处理中, 21/50=完成, 30=失败
- 轮询用 `/mweb/v1/get_history_by_ids` 每 2 秒查一次

### 图片模型映射
```
5.0-lite → high_aes_general_v50
4.5 → high_aes_general_v40l
4.1 → high_aes_general_v41
4.0 → high_aes_general_v40
3.1 → high_aes_general_v30l_art_fangzhou:general_v3.0_18b
3.0 → high_aes_general_v30l:general_v3.0_18b
```

### 视频模型 (Seedance)
```
seedance-2.0-pro / seedance-2.0-fast / seedance-2.0-mini
seedance-1.5-pro
```

## 其他可逆向的平台

LLM-Red-Team 系列（基于同一模式）：
- Kimi → kimi-free-api
- 豆包 → doubao-free-api
- 通义千问 → qwen-free-api
- 智谱 → glm-free-api
- DeepSeek → deepseek-free-api ⚠️ 2026.7已确认失效：认证从Huawei WAF(HWWAFSESID)迁移到AWS WAF(aws-waf-token)，token存localStorage而非cookie，API端点全返回HTML。需浏览器注入JS取token，暂无纯cookie方案。
- 阶跃星辰 → step-free-api
- 海螺 AI → hailuo-free-api

## 注意事项

1. 仅限自用，禁止对外提供服务或商用
2. 逆向 API 不稳定，官方随时可能改接口
3. 签名机制会定期更新（版本号、密钥等）
4. sessionid 会过期，需定期刷新
5. 每天有免费额度限制（即梦是 66 积分/天）

## 参考文件

- `scripts/jimeng_api.py` — 即梦/Seedance 完整 Python 实现（图片+视频生成+积分查询）
- `references/jimeng-reverse-detail.md` — 逆向过程实录（含调试日志和踩坑记录）
- `references/bailian-integration.md` — 阿里云百炼免费 API 接入指南（OpenAI + Anthropic 双接口）

## 关联技能

- `agent-ecosystem-scanner` — Loopy 闭环 + Seedance 生态
- `browser-automation` — 用于自动获取 sessionid
- `superpowers-workflow` — 短视频创作闭环设计
