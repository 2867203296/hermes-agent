# Windows 音频设备故障排查（唤醒词）

## 症状：唤醒词不触发但 /voice on 正常

`/wake on` 显示监听中，说唤醒词没反应，但 `/voice on`（Ctrl+B 录音）正常。

## 根因：MME 驱动间歇性静音

MME hostapi 在持续监听场景下会反复掉线：
```
wake word: mic delivers only silence (peak<=10 for 10s)
wake word: mic audio detected — stream healthy
```
交替出现，实际触发窗口被静音覆盖，所以永远唤不醒。

## 解决：切到 WASAPI 设备

### 1. 列出所有输入设备
```python
import pyaudio
p = pyaudio.PyAudio()
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    if info['maxInputChannels'] > 0:
        print(f"[{i}] {info['name']} | hostapi={info['hostApi']} | rate={int(info['defaultSampleRate'])}")
p.terminate()
```

hostapi 映射：0=MME, 1=DirectSound, 2=WASAPI, 3=WDM-KS

### 2. 选 WASAPI 设备（hostapi=2）
```bash
hermes config set wake_word.input_device <WASAPI设备索引>
```

### 3. 重载并测试
```
/reload
/wake on
```
说唤醒词，看日志确认 `wake word: listening` 出现且不再报 silence warning。

## 为什么 /voice on 不受影响

`/voice on` 和 `/wake on` 使用不同的 PortAudio 流——前者按需打开，后者持续监听。MME 在持续流上更容易出问题。WASAPI 专为低延迟实时音频设计，持续监听稳定。
