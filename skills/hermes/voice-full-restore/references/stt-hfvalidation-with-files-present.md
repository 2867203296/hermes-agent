# STT: HFValidationError 但模型文件齐全

## 症状

- 说话没反应，Ctrl+B 录音后无文字输出
- 日志报 `HFValidationError: Repo id must be in the form 'namespace/repo_name': 'D:/sofeware/...'`
- 但 `ls` 检查模型目录，5 个文件齐全（config.json, model.bin, tokenizer.json, vocabulary.txt, README.md）
- `python -c "import os; print(os.path.isdir('D:/sofeware/...'))"` 返回 True

## 根因

faster-whisper 的 `download_model()` 在 Windows 上间歇性不识别本地路径，路径中包含盘符（`D:`）和目录结构时，`os.path.isdir()` 在某些调用上下文中返回 False，触发 HuggingFace 下载流程 → HF 校验拒绝非标准 repo ID。

## 修复

Patch `tools/transcription_tools.py` 的 `_load_local_whisper_model` 函数：

```python
def _load_local_whisper_model(model_name: str):
    import os as _os
    from faster_whisper import WhisperModel

    # Normalise Windows paths so faster-whisper recognises them as local dirs
    _model_arg = model_name
    if _os.path.isdir(model_name):
        _model_arg = _os.path.abspath(model_name).replace("\\", "/")

    try:
        return WhisperModel(_model_arg, device="auto", compute_type="auto")
    except Exception as exc:
        if not _looks_like_cuda_lib_error(exc):
            # HFValidationError on local paths: retry with CPU
            if "Repo id must be" in str(exc) and _os.path.isdir(model_name):
                logger.warning(
                    "faster-whisper path detection failed (%s) — retrying CPU (int8).",
                    exc,
                )
                return WhisperModel(_model_arg, device="cpu", compute_type="int8")
            raise
        # ... existing CUDA fallback ...
```

### 两步改动

1. **路径规范化**：`os.path.abspath()` + `replace("\\", "/")` — 确保路径格式一致
2. **HF 错误兜底**：如果路径确实是目录但 faster-whisper 报 `HFValidationError`，直接用 CPU/int8 模式加载（跳过 auto 检测）

## 验证

```bash
# 直接测试加载
D:/Hermes/hermes-agent/.venv/Scripts/python.exe -c "
from faster_whisper import WhisperModel
m = WhisperModel('D:/sofeware/cache/modelscope/models/Systran/faster-whisper-medium', device='cpu', compute_type='int8')
print('OK')
"
```

## 生效

需要 `/reload` 重启 Hermes。
