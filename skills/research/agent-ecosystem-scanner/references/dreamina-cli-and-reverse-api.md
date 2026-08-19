# 即梦 Dreamina CLI 与网页逆向 API

## Dreamina CLI (官方)

即梦（Jimeng/Seedance）提供了官方 CLI 工具 `dreamina`。

**安装**：
```bash
# 网页一键安装（Linux/macOS）
curl -fsSL https://jimeng.jianying.com/cli | bash

# Windows 手动下载
# 下载地址: https://lf3-static.bytednsdoc.com/.../dreamina_cli_windows_amd64.exe
```

**版本**: v1.4.10 (2026-06-26)

**功能**:
- 文本生成图像、图像编辑
- 文生视频、图生视频（Seedance 2.0 全系）
- 支持 2K/4K 分辨率
- OAuth Device Flow 登录
- session 管理

**限制**: 需要 VIP 会员（高级或以上），普通账号报"没有使用权限"。

**模型列表**:
- 图片: 5.0 Lite, 4.7, 4.6, 4.5, 4.1, 4.0, 3.1, 3.0, 2.0 Pro
- 视频: Seedance 2.0 Pro/Fast/Mini, Seedance 1.5 Pro, 3.0 Pro/3.0/3.0 Fast

## 网页 Cookie 逆向 API

当 CLI 因会员限制不可用时，可用网页版 cookie 直接调内部 API。

### 核心端点

| 端点 | 方法 | 用途 |
|------|------|------|
| `/mweb/v1/aigc_draft/generate` | POST | 提交生成任务 |
| `/mweb/v1/get_history_by_ids` | POST | 轮询结果 |
| `/commerce/v1/benefits/user_credit` | POST | 查询积分 |

### 签名机制

即梦 API 需要请求签名以防止直接调用：

```
Sign = MD5("9e2c|{uri后7位}|7|5.8.0|{unix_timestamp}||11ac")
```

同时需要 Cookie 中的 `sessionid` 和多个伪造 cookie（`_tea_web_id`, `uid_tt` 等）。

### 请求头

```
Appid: 513695
Appvr: 5.8.0
Pf: 7
Device-Time: {unix_timestamp}
Sign: {md5_signature}
Sign-Ver: 1
```

### 公共查询参数

所有请求必须带：`aid=513695&device_platform=web&region=CN&webId=...`

### 图片生成请求格式

核心在 `draft_content.component_list[0].abilities.generate.core_param`，包含 model、prompt、image_ratio、large_image_info 等。

### 参考实现

- `D:/Hermes/scripts/jimeng_api.py` — 纯 Python 实现，完全兼容
- GitHub: `jimeng-free-api-all` (413⭐) — TypeScript 全栈版本，带 Web 控制台

## 国产大模型统一 OpenAI 网关

LLM-Red-Team 项目系列实现了将各大国产模型的网页版转为 OpenAI 兼容 API 的模式。

已有覆盖:
- Kimi (`kimi.moonshot.cn`)
- 豆包 (`doubao.com`)
- 通义千问 (`tongyi.aliyun.com`)
- 智谱 (`chatglm.cn`)
- DeepSeek (`chat.deepseek.com`)
- 阶跃星辰 (`yuewen.cn`)
- 即梦 (`jimeng.jianying.com`)

参考实现: `D:/Hermes/scripts/free_api_router.py`

通用模式:
1. 浏览器登录目标网站
2. F12 获取 cookie（名称各异：sessionid/userToken/refreshToken 等）
3. 设置环境变量或传 Authorization header
4. 请求 OpenAI 兼容端点自动路由到对应服务
