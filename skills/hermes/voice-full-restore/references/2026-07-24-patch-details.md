# 2026-07-24 唤醒词补丁 — 精确操作记录

## 版本环境

- Hermes Agent: v0.18.x (server.py ~17015行)
- 修改前 server.py 无 `_voice_wake_active` 等符号

## grep 定位命令

```bash
# 补丁 A 插入点
grep -n 'def _voice_mode_enabled' tui_gateway/server.py

# 补丁 B 插入点  
grep -n 'if not enabled:' tui_gateway/server.py
# voice.toggle off 分支在后面的匹配行

# 补丁 C 修改点
grep -n 'started = start_continuous' tui_gateway/server.py
```

## 补丁 A：patch 工具 old_string / new_string

old_string 匹配锚点：
```

def _voice_mode_enabled() -> bool:
```

new_string 在前面插入 52 行唤醒词状态机。

## 补丁 B：patch 工具

old_string:
```
        if not enabled:
            # Disabling the mode must tear the continuous loop down; the
            # loop holds the microphone and would otherwise keep running.
            try:
                from hermes_cli.voice import stop_continuous
```

new_string 在第一行注释后插入 `_reset_voice_wake_state()`。

## 补丁 C：patch 工具

old_string:
```
            started = start_continuous(
                on_transcript=lambda t: _voice_emit("voice.transcript", {"text": t}),
```

new_string 在前面加 `_reset_voice_wake_state()`，lambda 改为 `_voice_handle_transcript(t)`。

## Barge-in 禁用

不能用 patch 编辑 config.yaml（Hermes 拒绝），用：
```bash
D:/Hermes/hermes-agent/.venv/Scripts/hermes.exe config set voice.barge_in false
```

## TTS 播放修复

文件 `tools/voice_mode.py`，函数 `play_audio_file()`。

定位：`logger.warning("No audio player available for %s", file_path)` 之前插入 Windows 回退。

old_string:
```
    logger.warning("No audio player available for %s", file_path)
    return False
```

new_string: 在其前插入 cmd /c start → PowerShell 两级回退。
