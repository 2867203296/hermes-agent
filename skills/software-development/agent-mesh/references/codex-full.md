# Codex CLI 完整参考

## 安装
- `npm install -g @openai/codex`
- 必须 `pty=true`
- 必须在 git repo 内运行

## 使用

```bash
# One-shot
codex exec "Fix bug #42" --full-auto

# 更危险但更灵活
codex exec "Refactor auth" --yolo

# 非 git 目录的临时项目
cd $(mktemp -d) && git init && codex exec "Build snake game in Python"
```

## 后台模式
```bash
terminal(codex exec --full-auto "task", background=true, pty=true)
process(action="poll", session_id="<id>")
process(action="submit", session_id="<id>", data="yes")
```

## 关键 Flags
| Flag | 效果 |
|------|------|
| `exec "prompt"` | One-shot |
| `--full-auto` | 沙盒内自动批准 |
| `--yolo` | 无沙盒无批准 |
| `--sandbox danger-full-access` | gateway 环境兜底 |

## Pitfalls
- 必须 git repo
- 必须 pty=true
- Gateway 环境可能需 --sandbox danger-full-access
