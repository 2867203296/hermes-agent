# Windows TTS 播放无声修复（ffplay 被 WDAC 阻止）

> 2026-07-24 已打补丁 | 2026-07-17 发现

## 问题

`auto_tts: true` 且 TTS MP3 正常生成，但没有声音播放。

## 根因

`tools/voice_mode.py:1049` 的 `play_audio_file()` 在 Windows 上唯一播放器是 ffplay，被 WDAC 阻止（`WinError 4551`），静默返回 `False`。

## 修复（已应用 2026-07-24）

在 `play_audio_file()` 的 `logger.warning("No audio player available...")` / `return False` 之前插入：

```python
# Windows fallback: ffplay may be blocked by WDAC/AppLocker (WinError 4551).
if system == "Windows":
    # Fallback 1: cmd /c start
    try:
        subprocess.run(
            ["cmd", "/c", "start", "", file_path],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=30,
        )
        return True
    except Exception as e:
        logger.debug("Windows cmd start player failed: %s", e)
    # Fallback 2: PowerShell MediaPlayer
    try:
        ps_script = (
            f"Add-Type -AssemblyName PresentationCore; "
            f"$p=New-Object System.Windows.Media.MediaPlayer; "
            f"$p.Open('{file_path}'); $p.Play(); "
            f"Start-Sleep -Seconds 10"
        )
        subprocess.run(
            ["powershell", "-Command", ps_script],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=35,
        )
        return True
    except Exception as e:
        logger.debug("Windows PowerShell player failed: %s", e)
```

**目标文件**：`D:\Hermes\hermes-agent\tools\voice_mode.py`

**注意**：Hermes 更新会覆盖此补丁。验证命令：
```bash
grep -c "Windows fallback" /d/Hermes/hermes-agent/tools/voice_mode.py
```

## 调用链

```
cli.py:_voice_speak_response() (L11248)
  → tts_tool.py:text_to_speech_tool()
    → voice_mode.py:play_audio_file() (L1049)
```

修一处全通（CLI 语音模式、TUI 网关都走这个函数）。

## 临时绕过（无需补丁）

```bash
cmd.exe /c start "" "音频文件.mp3"
```
