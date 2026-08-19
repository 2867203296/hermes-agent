# Windows TTS 播放修复：ffplay 被应用控制策略阻止

> 2026-07-17 | 调试发现

## 症状

- Hermes CLI 语音模式 (`/voice on`) 已开启
- `auto_tts: true` 配置正确
- TTS 文件生成正常（MP3 在 `%TEMP%\hermes_voice\` 下）
- 但 **没有声音播放**
- `voice_compatible: false` 在 text_to_speech 返回中

## 根因

`play_audio_file()` 函数（`tools/voice_mode.py:1043`）在 Windows 上只支持两种播放器：

1. **sounddevice** — 仅 WAV 文件，MP3 不走这条
2. **ffplay** — 唯一的跨平台回退（`afplay` 是 macOS 专属，`aplay` 是 Linux 专属）

当 `ffplay.exe` 被 Windows 应用控制策略（WDAC/AppLocker）阻止时，`subprocess.Popen` 报 `WinError 4551`：

```
OSError: [WinError 4551] 应用程序控制策略已阻止此文件。
```

`play_audio_file` 捕获此异常后输出 `logger.debug("System player ffplay failed: ...")`，然后 `logger.warning("No audio player available")` 并静默返回 False。

## 诊断

### 1. 确认 ffplay 存在且在 PATH

```bash
which ffplay
# 预期: /d/sofeware/ffmpeg/bin/ffplay
```

### 2. 测试 ffplay 能否运行

```python
import subprocess
subprocess.run(['ffplay', '-version'], capture_output=True)
# 如果报 WinError 4551 → 被策略阻止
```

### 3. 验证 TTS 文件生成

```python
from tools.voice_mode import play_audio_file
play_audio_file(r'D:\Hermes\cache\audio\test_direct.mp3')
# 输出 "No audio player available" → 走不了播放通路
```

## 临时绕过

用 Windows 系统播放器直接播：

```bash
cmd.exe /c start "" "D:\Hermes\cache\audio\test_direct.mp3"
```

或 PowerShell：

```powershell
powershell -Command "Add-Type -AssemblyName PresentationCore; \$player = New-Object System.Windows.Media.MediaPlayer; \$player.Open('FILE.mp3'); \$player.Play(); Start-Sleep -Seconds 5"
```

## 永久修复

在 `tools/voice_mode.py` 的 `play_audio_file` 函数中，为 Windows 添加 fallback：

```python
# 在 ffplay 失败后、返回 False 之前加：
if system == "Windows":
    # Fallback 1: PowerShell MediaPlayer
    ps_cmd = [
        "powershell", "-Command",
        f"Add-Type -AssemblyName PresentationCore; "
        f"$p=New-Object System.Windows.Media.MediaPlayer; "
        f"$p.Open('{file_path}'); $p.Play(); "
        f"Start-Sleep -Seconds 10"
    ]
    try:
        subprocess.run(ps_cmd, timeout=15, ...)
        return True
    except:
        pass
    
    # Fallback 2: cmd start (最简单)
    try:
        subprocess.run(["cmd", "/c", "start", "", file_path], ...)
        return True
    except:
        pass
```

## 影响范围

- `hermes_cli/voice.py:speak_text()` — CLI 语音模式 TTS 播放
- `hermes_cli/cli.py:_voice_speak_response()` — CLI 回复自动朗读
- `tui_gateway/server.py:speak_text` — TUI 网关 TTS 播放

三条通路走到最后都是 `play_audio_file()`，修一处全通。

## 关联

- [[Hermes 语音闭环]]
- [[TTS 语音合成]]
- Windows 环境变量: ffmpeg 在 `D:\sofeware\ffmpeg\bin\`
