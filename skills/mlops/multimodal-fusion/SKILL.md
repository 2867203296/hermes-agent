---
name: multimodal-fusion
description: 多模态融合：图文音视频统一理解+Agent驱动多媒体。借鉴 GPT-5 原生多模态 + Claude Opus 5 视觉+音频
version: 1.0.0
triggers:
  - 多模态
  - 看图片
  - 识别语音
  - 视频分析
  - 截图理解
  - vision
  - 读图
---

# Multimodal Fusion — 多模态融合

当前：vision_analyze（看图）+ computer_use capture（截图）+ STT（语音识别）。各自独立，没有融合。

v1.0 目标：**不是三个独立通道，而是一个统一的多模态感知层。**

## 一、统一感知模型

```
用户输入 → 多模态感知层 → Agent推理 → 多模态输出
  ├─ 文字
  ├─ 图片 → vision_analyze → 结构化描述 → 融入上下文
  ├─ 语音 → STT转录 → 文本 → 融入上下文
  ├─ 截图 → computer_use capture → 元素识别 → 融入上下文
  └─ 视频 → 抽帧 → vision_analyze × N → 时序分析
```

## 二、跨模态推理

不单独处理每种输入，而是跨模态关联：

| 场景 | 融合方式 |
|------|----------|
| 用户发了截图+"这个怎么修" | 截图→错误定位 + 文字→理解意图 = 精准答案 |
| 语音说"看这个" + 同时截图 | STT转文字 + screenshot同步 = 上下文绑一起 |
| "上次那个红色按钮在哪" | session_search(截图历史) + vision_analyze = 历史UI元素定位 |
| 视频教程+文字提问 | 视频抽帧→关键帧 + 文字→问题定位 = 精准时刻 |

## 三、多模态记忆

```
截图 → vision_analyze → 结构化描述 → 存入 memory
  "上次错误弹窗: 标题'Connection Failed', 按钮'Retry', 时间: 14:23"
```

下次用户说"刚才那个弹窗"→ memory 直接命中，不用再看截图。

## 四、Agent 驱动的多媒体

借鉴 pireel 的 Agent 驱动编辑器模式：

```
Agent 不是"看视频"，是"操控视频编辑器"
  ├─ video-creation-pipeline: 选题→脚本→即梦生成→FFmpeg编辑
  ├─ thinking-visualization: 输出思维树HTML/SVG
  └─ agent-visualization-flint: 输出ECharts图表
```

## 五、当前能力矩阵

| 输入 | 工具 | 状态 | 融合目标 |
|------|------|------|----------|
| 图片 | vision_analyze | ✅ | +上下文关联 |
| 截图 | computer_use capture | ✅ | +元素识别 |
| 语音 | STT (Whisper) | ✅ | +说话人区分 |
| 视频 | ⚠️ 无直接工具 | 🟡 | +关键帧提取 |
| 音频 | ⚠️ 无直接工具 | 🟡 | +声音事件检测 |
| 图表 | ⚠️ 无直接工具 | 🟡 | +数据提取 |

## 六、快速融合检查

每次收到用户输入时自问：
1. 这是纯文字还是混合输入？
2. 如果有图片/截图，和文字有关联吗？
3. 如果有语音，需要结合之前的文字上下文吗？

→ 有关联就融合处理，不要分开独立分析。
