# Free API 生态：网页逆向转 API (2026-07-04)

> 核心模式：抓网页端 sessionid/cookie → Python 模拟请求 → 免费调用
> 关联技能：`agent-ecosystem-scanner`
> 实现脚本：`D:/Hermes/scripts/jimeng_reverse_api.py`

## LLM-Red-Team free-api 系列

统一模式，覆盖国内主流 AI 服务。⚠️ 原始仓库（LLM-Red-Team）已被下架，仅 fork 存活。

| 项目 | 目标服务 | 备注 |
|------|---------|------|
| kimi-free-api | Moonshot Kimi | 最早出圈，模式标杆 |
| deepseek-free-api | DeepSeek | |
| doubao-free-api | 字节豆包 | |
| qwen-free-api | 阿里通义千问 | |
| glm-free-api | 智谱清言 | |
| step-free-api | 阶跃星辰 | |
| jimeng-free-api | 即梦/Seedance | 图像+视频，日送66积分 |
| spark-free-api | 讯飞星火 | |
| hailuo-free-api | MiniMax海螺 | |
| metaso-free-api | 秘塔AI | |

## 通用实现原理（五步法）

所有平台同一套路，不需要 Docker：

1. **获取凭证**：登录目标平台 → F12 → Application → Cookies → 复制 sessionid
2. **抓取端点**：Network 标签 → 触发操作 → 找到 XHR 请求 → 复制 cURL
3. **模拟请求**：Python 带 Cookie header 发送同样请求
4. **解析响应**：提取结果或任务 ID → 轮询状态
5. **可选包装**：转成 OpenAI 兼容格式（非必须，Hermes 可直接调原生格式）

核心代码：
```
headers = {"Cookie": f"sessionid={sessionid}", "Content-Type": "application/json"}
resp = requests.post("https://平台域名/api/内部端点", headers=headers, json=payload)
```

## 即梦 / Seedance 专项

### 本机实现
`D:/Hermes/scripts/jimeng_reverse_api.py` — 纯 Python 零依赖，内置三种模式：
- `quota` — 查剩余积分
- `discover` — 自动探测真实 API 端点（端点会随版本变化）
- `capture` — 打印抓包指南
- `gen <提示词>` — 生成图片

用法：`python jimeng_reverse_api.py <sessionid> discover`

### 已知端点 (2026-07-04 实测)

⚠️ 以下路径已实测，随版本变化：

| 端点 | 方法 | 结果 | 说明 |
|------|------|------|------|
| `/mweb/v1/aigc_draft/generate` | POST | "invalid parameter" | ✅ 端点存在，参数格式待破解 |
| `/passport/user/info/` | GET | error_code 22 "非法应用" | 有 App 级反逆向 |
| `/api/v1/images/generations` | POST | HTML（404） | ❌ 不存在 |
| `/api/v1/video/generations` | POST | HTML（404） | ❌ 不存在 |
| `/api/v1/user/quota` | GET | HTML（404） | ❌ 不存在 |

关键发现：即梦有反爬机制，单纯 Cookie 不够，端点路径与 LLM-Red-Team 早期版本不同。

### 推荐方式（已验证）

不要猜端点。浏览器 F12 → Network → 手动触发生成 → 右键复制 cURL → Python 转换。这是唯一可靠的方法。

### Seedance 版本
- 2.0：即梦内置，1080p，每日 66 积分免费
- 2.5：4K + 真实人脸，需 muapi.ai（付费）或火山引擎官方 API

## Loopy — Agent 工作流循环库

- **项目**：Forward-Future/loopy (2,357 星)
- **定位**：AI Agent 可复用工作流闭环的公开目录
- **公开目录**：https://signals.forwardfuture.com/loop-library/
- **目录格式**：catalog.json / catalog.txt / llms.txt — 直接 curl 可读
- **与短视频相关**：
  - 编号026 Infinite Clickbait — YouTube 缩略图迭代
  - 编号060 Weekly Content Experiment — 六周内容格式实验
  - 编号018 Product Update Podcast — 自动播客生成

## 对 Hermes 的价值

| 方向 | 价值 | 优先级 |
|------|------|--------|
| jimeng_reverse_api.py | 零依赖本地调用，短视频闭环核心 | P0 |
| Loopy 工作流模板 | 直接复制已验证的 Agent 循环 | P1 |
| 其他 free-api | 扩充 Hermes 可调用的免费模型池 | P2 |

## 语音识别陷阱

- "Sendance" / "Seed Dance" → **Seedance**（字节视频生成）
- "露比" / "鲁比" → **Loopy**（Agent 工作流库）

## 注意事项

- 逆向 API 不稳定，官方随时改端点或封号
- 仅限自用学习，禁止商用
- 原始 GitHub 仓库可能已被平台方要求下架，用 fork 或自行实现
