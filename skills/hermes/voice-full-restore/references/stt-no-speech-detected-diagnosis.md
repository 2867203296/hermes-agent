# STT: "No speech detected" 诊断实录

## 症状

用户说话，Hermes 录音正常（WAV 文件有峰值>2000），但连续 3 次返回空转录后自动停止：

```
Recording... (auto-stops on silence)
Silence detected, auto-stopping...
Preparing local STT model...
No speech detected 3 times, continuous mode stopped.
```

agent.log 表现：
```
INFO  tools.voice_mode: Voice recording started (rate=44100, channels=1)
INFO  tools.voice_mode: Voice recording stopped (20.6s, 905392 samples)
INFO  tools.voice_mode: WAV written: recording_XXXX.wav (1810828 bytes)
INFO  tools.transcription_tools: Transcribed recording_XXXX.wav via local whisper (lang=zh, 20.5s audio)
INFO  tools.voice_mode: Filtered Whisper hallucination: ''    ← 关键行！
```

## 根因

**Silero VAD（faster-whisper 内置语音活动检测）把真实语音判为静音**。

流程：
1. 用户说话 → 麦克风捕获（WAV 峰值 29091，有声比例 54%）
2. faster-whisper 内置 VAD 处理音频 → 误判为静音 → 过滤掉
3. Whisper 收到空音频 → 无 segments → `_join_confident_segments` 返回 ""
4. `transcribe_recording` 调用 `is_whisper_hallucination("")` → 返回 True
5. 日志输出 `Filtered Whisper hallucination: ''`
6. 连续 3 次后 continuous mode 自动退出

## 验证方法

拿真实录音文件直接测试，对比 vad_filter=True vs False：

```bash
D:/Hermes/hermes-agent/.venv/Scripts/python.exe -c "
from faster_whisper import WhisperModel
f = 'D:/sofeware/cache/Temp/hermes_voice/recording_XXXX.wav'
m = WhisperModel('D:/sofeware/cache/modelscope/models/Systran/faster-whisper-medium', device='cpu', compute_type='int8')

# 关 VAD
segs, _ = m.transcribe(f, beam_size=5, language='zh', vad_filter=False, condition_on_previous_text=False)
print('无VAD:', ' '.join(s.text.strip() for s in segs))

# 开 VAD  
segs2, _ = m.transcribe(f, beam_size=5, language='zh', vad_filter=True, condition_on_previous_text=False)
print('VAD:', ' '.join(s.text.strip() for s in segs2))
"
```

预期结果：无VAD 有正常中文输出，VAD 返回空 → 确认 Silero VAD 是凶手。

## 修复

```bash
hermes config set stt.local.vad false
hermes config set stt.local.device cpu
hermes config set stt.local.compute_type int8
hermes config set stt.local.no_speech_prob_threshold 0.9
hermes config set stt.local.logprob_threshold -3.0
```

## 误判澄清

- **44100Hz 不是问题**：已验证 44100Hz WAV 转录正常
- **HFValidationError 不是直接原因**：日志显示 CUDA fallback 后转录成功完成，只是结果被 VAD/幻觉过滤清空
- **不是 Hermes 崩溃**：是连续 3 次空转录后 graceful exit，不是 crash
