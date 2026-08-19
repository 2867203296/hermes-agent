# Seedance API 接入指南

字节跳动 Seedance 全模态 AI 视频生成模型接入参考。

## 版本

| 版本 | 特性 | 状态 |
|------|------|------|
| Seedance 2.0 | 文生视频/图生视频, 1080p | 上一代 |
| Seedance 2.5 | 原生 4K, 长片段, 高级音频, 角色一致性, 真实人脸 | 最新 |
| Seedance 2 Mini | 轻量版 | 更快但质量低 |

## API 接入方式

### 方式 A：火山引擎官方 API
- 地址：volcengine.com（字节官方云平台）
- 认证：需企业实名认证
- 免费额度：有，但需认证后开通
- 适合：正式项目、国内合规

### 方式 B：muapi.ai 第三方网关
- 地址：muapi.ai
- 认证：注册即用，无需企业认证
- 付费：按量计费，无免费额度
- Python 封装：`pip install seedance-2-api`
- GitHub：SamurAIGPT/Seedance-2.5-API (424⭐)

```python
# 基本用法
from seedance_2_api import SeedanceAPI

api = SeedanceAPI(api_key="your_muapi_key")

# 文生视频
result = api.text_to_video(
    prompt="A cinematic drone shot of mountains at sunset",
    duration=5,  # 秒
    resolution="1080p"
)

# 图生视频
result = api.image_to_video(
    image_url="https://example.com/image.jpg",
    prompt="Make the waterfall flow realistically",
    duration=5
)
```

### 方式 C：GitHub 直接调用
- Anil-matcha/Seedance-2-API (322⭐) — 覆盖 2.0 + 2.5 + Mini
- Anil-matcha/awesome-seedance-2.5-api-prompts (227⭐) — 提示词库

## 关键能力

- **真实人脸**：业界最好的面部保真度，自然表情、皮肤细节、跨帧身份一致性
- **4K 原生**：2.5 版支持原生 4K 输出
- **角色一致性**：跨镜头保持同一角色外观
- **审查较松**：比同类产品内容策略更宽松

## 语音识别陷阱

用户口述时 "Seedance" 经常被识别为 "Sendance"、"Seed Dance"、"C-dance" 等。
听到这些变体时，应自动纠正为 Seedance。

## 逆向接入实战记录 (2026-07-04)

用 sessionid 尝试直接调即梦内部 API 的发现：

### 认证层
- 主页可访问（200 + HTML），Cookie 认证有效
- `/passport/user/info/` 返回 `error_code: 22`，msg=`非法应用` — 有 App 级别反逆向校验，单纯 Cookie 不够通过用户信息接口
- 可能需要额外的 header（如 `x-api-version`、app signature）才能通过鉴权

### API 端点探索
- ❌ `/api/v1/images/generations` → 返回 HTML（端点不存在，回退到 SPA）
- ❌ `/api/v1/video/generations` → 返回 HTML（端点不存在）
- ✅ `/mweb/v1/aigc_draft/generate` → 返回 `ret: "1000", errmsg: "invalid parameter"` — **端点存在但参数格式未知**
- 尝试了多种参数组合（`{image_num, prompt}`, `{n, prompt, width, height}`, `{aigc_data}`, `{model, prompt, num}`）均返回 "invalid parameter"

### 内部平台信息
首页 HTML 中暴露了内部标识：`platform.dreamina.goofy_server`、cluster/region（CN/hl）等架构信息，可用于推断真实 API 网关地址。

### 推荐方案
逆向端点参数格式困难时，最可靠方式是：浏览器 F12 Network 标签 → 手动触发生成 → 右键复制 cURL → 转为 Python。这是所有 free-api 项目实际采用的端点发现方式。

### DevTools 导航（Edge 中文 UI）

用户常见困惑：找不到 Cookie。正确路径：
1. F12 打开开发者工具
2. 顶部标签最右边 `>>` 双箭头展开隐藏标签
3. 选"应用程序"（不是"源代码"！Sources 只有 JS 文件没有 Cookie）
4. 左侧 Storage → Cookies → 点域名 `jimeng.jianying.com`
5. 搜索框输入 `sessionid` 过滤，复制值

### 短视频闭环场景

Seedance 适合作为短视频创作工作流中的「生成」环节：
1. 选题挖掘 → Agent 扫描热点
2. 脚本生成 → LLM 写脚本
3. **视频生成 → Seedance API**
4. 剪辑优化 → 自动剪辑
5. 数据复盘 → 播放量/互动分析 → 回到步骤 1
