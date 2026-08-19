# 国产大模型免费 API 逆向状态追踪

最后更新：2026-07-04

## 当前状态总览

| 服务 | 状态 | 端点 | 备注 |
|------|------|------|------|
| 即梦 (jimeng) | ✅ 全通 | jimeng.jianying.com 内部 API | 图像+视频，sessionid cookie 认证，每天 66 积分 |
| DeepSeek | ❌ 认证变更 | `/api/v0/chat/completions` | 旧 HWWAF cookie 全失效，改用 AWS WAF token（存 localStorage），API 端点全返回 HTML |
| Kimi | ⚠️ JWT 过期 | `/api/chat/{id}/completion/stream` | 需重新登录抓取 kimi-auth JWT |
| 豆包 (doubao) | ⚠️ 待逆向 | `/chat/completion` | 需动态 msToken + a_bogus 签名 |
| 通义千问 | 📋 占位 | — | 未逆向 |
| 智谱 | 📋 占位 | — | 未逆向 |
| 阶跃星辰 | 📋 占位 | — | 未逆向 |

## 本地脚本

| 脚本 | 路径 | 功能 |
|------|------|------|
| free_api_router.py | D:\Hermes\scripts\free_api_router.py | 统一 OpenAI 网关（端口 8800），支持即梦/DeepSeek/Kimi/豆包 |
| jimeng_api.py | D:\Hermes\scripts\jimeng_api.py | 即梦逆向（含签名/SOM/轮询），图片+视频 |
| jimeng_reverse_api.py | D:\Hermes\scripts\jimeng_reverse_api.py | 即梦简化版逆向 |

## DeepSeek 认证变更详情（2026-07）

### 旧方案（已失效）
- Cookie：HWWAFSESTIME + HWWAFSESID + ds_session_id
- 华为 WAF，IP 封禁后等几分钟解封

### 新方案（未攻克）
- 浏览器 DevTools 仅显示 1 个 cookie：`aws-waf-token`
- 实际认证 token 存储在 localStorage（`__ds_remote_feature_store` 等）
- API 端点 `/api/v0/chat/completions` 无论带什么 cookie 都返回 HTML SPA 页面
- 即使通过代理更换 IP，旧 cookie 和新的 aws-waf-token 均无法通过 API 认证
- 需要完整浏览器环境（执行 JS 获取 localStorage token）或逆向主 JS bundle

### 替代方案
- 阿里云百炼 CLI（bl）提供免费额度的 DeepSeek 等模型
- 百炼 Coding Plan：`https://coding.dashscope.aliyuncs.com/apps/anthropic`（Anthropic 兼容格式）
- OpenClaw + 百炼 Coding Plan 组合

## 老 cookie 存档（已失效）
```
HWWAFSESTIME=1783150379400
HWWAFSESID=812a4a30ae1456d534d
ds_session_id=b67a59625cbc4e8390e64f4ea6337704
```
