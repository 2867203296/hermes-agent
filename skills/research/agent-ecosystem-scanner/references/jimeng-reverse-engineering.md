# 即梦(Jimeng)逆向工程实录

**日期**: 2026-07-04 | **结论**: 官方有 CLI，优先使用，逆向作为备选

## 官方 CLI (推荐)

即梦 v1.4.10 提供官方 CLI `dreamina`:
```bash
# 安装
curl -fsSL https://jimeng.jianying.com/cli | bash

# Windows 直接下载
# https://lf3-static.bytednsdoc.com/obj/eden-cn/psj_hupthlyk/ljhwZthlaukjlkulzlp/dreamina_cli_beta/dreamina_cli_windows_amd64.exe
```

官方 CLI 优势:
- 无需 sessionid cookie 维护
- 无需签名计算
- 无需模型参数适配
- 自带 SKILL.md 给 AI Agent
- 专为 OpenClaw 做 TOOLS.md 注入

## 逆向 API (备选)

### 社区项目
- `zhizinan1997/jimeng-free-api-all` (413⭐) — 最活跃的维护分支，OpenAI 兼容
- `wwwzhouhui/jimeng-mcp-server` (74⭐) — MCP 服务器，可直接接入 Hermes

### 逆向关键参数

**Sign机制**: MD5(`9e2c|{uri后7位}|7|5.8.0|{timestamp}||11ac`)

**必需请求头**:
```
Device-Time: {unix_timestamp_seconds}
Sign: {md5_hex}
Sign-Ver: 1
Appid: 513695
Appvr: 5.8.0
Pf: 7
Cookie: sessionid={token};sid_guard={token}%7C{ts}%7C5184000%7C...;uid_tt={uuid32};...
```

**公共查询参数（所有请求必带）**:
```
aid=513695&device_platform=web&region=CN&webId={random}
```

**API 端点**:
- 生成: `POST /mweb/v1/aigc_draft/generate?da_version=3.3.20&web_version=7.5.0`
- 轮询: `POST /mweb/v1/get_history_by_ids`
- 积分: `POST /commerce/v1/benefits/user_credit`

**请求体核心结构**:
```json
{
  "extend": {"root_model": "high_aes_general_v40l"},
  "submit_id": "{uuid}",
  "metrics_extra": "{json_string}",
  "draft_content": "{json_string}",
  "http_common_info": {"aid": 513695}
}
```

`draft_content` 内嵌 `component_list[0].abilities.generate.core_param` 包含 prompt/model/ratio/resolution。

**图片生成响应**: `data.aigc_data.history_record_id` → 轮询直到 `item_list[0].status` 为 21/50(成功) 或 30(失败)。

**常见错误码**:
- `1006`: 积分不足（2K 需 53 分，1K 需 1 分）
- `1000`: 参数格式错误
- `-3`: 签名/Cookie 验证失败

### Sessionid 获取
浏览器打开 `jimeng.jianying.com` 登录 → F12 → 应用程序(Application) → Cookies → `sessionid`。

### 模型映射
**图片**: `4.5` → `high_aes_general_v40l`, `5.0-lite` → `high_aes_general_v50`
**视频**: `seedance-2.0-fast` → `seedance_2_0_fast`, `seedance-2.0-pro` → `seedance_2_0_pro`

### Python 实现
`D:/Hermes/scripts/jimeng_api.py` — 完整逆向实现，支持图片+视频生成及自动轮询。
