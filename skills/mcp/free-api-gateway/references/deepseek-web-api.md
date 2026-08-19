# DeepSeek Web API 逆向

## 当前状态 (2026-07-04)：认证迁移，Cookie 方案失效

DeepSeek 已从华为 WAF (HWWAFSESID) 迁移至 AWS WAF，并将认证从 Cookie 迁到 localStorage。

### 实测结论
- DevTools Cookies 仅剩 `aws-waf-token`
- 旧 HWWAFSESTIME / HWWAFSESID / ds_session_id 已消失
- 仅传 aws-waf-token 或旧 cookie 链 → API 返回 SPA HTML 而非 JSON
- **纯 cookie 方案已不可用**

### 推测新认证链路
1. AWS WAF 挑战 → 获得 aws-waf-token
2. 前端 JS 存 token 到 localStorage（key 可能为 `__ds_remote_feature_store`）
3. API 请求携带 localStorage 中提取的 Bearer token

## 仍有效的部分

### 端点（未变）
- `POST https://chat.deepseek.com/api/v0/chat/completions`

### 请求格式（未变）
```json
{"messages": [{"role": "user", "content": "..."}], "model": "deepseek-chat", "stream": false}
```

### 必需请求头
```
Content-Type: application/json
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/142
Origin: https://chat.deepseek.com
Referer: https://chat.deepseek.com/
x-app-version: 20241130.1
x-client-locale: zh_CN
x-client-platform: web
```

## 下一步
- 需浏览器扩展注入 JS 读取 localStorage 中的 token
- 或等待社区逆向新方案
- `free_api_router.py` 中 `deepseek_chat()` 待更新
