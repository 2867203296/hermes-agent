# STT: whisper 模型丢失错误特征

## 症状
- 用户说话后无任何转录输出
- TTS 播放正常（能听到 Agent 语音回复）
- 配置：`stt.provider: local`，模型路径指向本地目录

## 错误日志特征

```
faster_whisper/utils.py", line 105, in download_model
huggingface_hub.errors.HFValidationError: Repo id must be in the form 
'repo_name' or 'namespace/repo_name': 
'D:/sofeware/cache/modelscope/models/Systran/faster-whisper-medium'
```

## 根因
faster-whisper 的 `WhisperModel(model_name)` 构造函数：
1. 先检查 `model_name` 是否为本地路径
2. 如果路径不存在 → 回退到 HF download，把路径当 repo ID
3. 绝对路径不是合法的 repo ID → 抛 `HFValidationError`

## 触发条件
- 模型目录被清理/迁移（如磁盘清理、手动删除）
- Hermes 更新后模型缓存路径变更
- ModelScope 缓存清理策略删除了旧模型

## 修复
重新下载模型到配置路径（见 SKILL.md 修复 5）

## 预防
- 模型目录加入备份白名单
- 定期检查 `hermes config get stt` 中的路径是否存在
