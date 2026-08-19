# v0.20.0 Wake Word 配置默认值

来源：`hermes_cli/config_defaults.py` lines 1573-1608

## 完整配置段

```yaml
wake_word:
  enabled: false                    # 默认关闭，/wake 或手动开启
  surface: "auto"                   # "auto" | "cli" | "tui" | "gui"
  input_device: null                # PortAudio 设备索引，null=系统默认
  provider: "openwakeword"          # "openwakeword" | "sherpa" | "porcupine"
  phrase: "hey hermes"              # sherpa: 这就是检测短语；其他引擎: 仅标签
  sensitivity: 0.6                  # 0.0-1.0，越高越严格（假触发越少）
  confirmation_frames: 3            # openWakeWord: 连续超阈值帧数（越高越严）
  start_new_session: true           # true=新会话, false=继续当前会话
  profile_routing: true             # sherpa: 多 profile 唤醒路由

  openwakeword:
    model: "hey_hermes"             # 内置: "hey_hermes"|"hey_jarvis"|"alexa"...
    inference_framework: ""         # ""=auto, "onnx", "tflite"

  sherpa:
    model_dir: ""                   # 空=首次使用时自动下载 zipformer 英文模型

  porcupine:
    keyword: "jarvis"               # 内置关键词或 .ppn 文件路径
```

## 三种引擎详解

### openWakeWord（默认，免费）
- 内置模型：hey_hermes, hey_jarvis, alexa, hey_mycroft 等
- 自定义模型：.onnx / .tflite 文件路径
- `confirmation_frames`：连续多少帧超阈值才触发（默认 3，降低假触发）
- macOS ARM64 自动选 tflite（onnx 有已知 bug）

### sherpa（免费，任意短语）
- **无需训练**，直接写任意文本短语（含中文）
- 首次使用自动下载 zipformer 英文小模型
- `profile_routing`：多 profile 时，每个 profile 的短语都监听，路由到对应 profile
- `phrase` 就是检测内容，不是标签

### porcupine（付费）
- 需 `PORCUPINE_ACCESS_KEY` 环境变量
- 内置关键词：jarvis, computer, bumblebee 等
- 自定义模型：Picovoice Console 生成的 .ppn 文件

## 在 Hermes 中的操作

```
/wake on        # 开启后台监听
/wake off       # 关闭
/wake status    # 查看当前状态
```

`/wake on` 会写入 `wake_word.enabled: true` 到 config.yaml，跨会话持久化。

## 关联配置

唤醒词搭配这些语音配置效果最佳：

```yaml
voice:
  auto_enable: true       # 启动时自动开启语音引擎
  auto_tts: true          # Agent 回复自动 TTS 播报
  barge_in: true          # 说话可打断 TTS（v0.20 新增）
  continuous_mode: true   # Agent 回复后自动重新监听
  silence_duration: 3.0   # 静音 3 秒后认为说完
```
