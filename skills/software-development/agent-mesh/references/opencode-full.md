# OpenCode CLI 完整参考

## 安装
- `npm i -g opencode-ai@latest`
- `opencode auth login`

## 使用

```bash
# One-shot（不需要 pty）
opencode run "Fix bug #42"

# 带上下文文件
opencode run "Review config" -f config.yaml -f .env

# 指定模型
opencode run "Refactor auth" --model openrouter/anthropic/claude-sonnet-4
```

## 交互式（需要 pty=true, background=true）
```bash
terminal(opencode, background=true, pty=true)
process(action="submit", session_id="<id>", data="task")
process(action="write", session_id="<id>", data="\x03")  # Ctrl+C 退出
```

## 关键 Flags
| Flag | 用途 |
|------|------|
| `run 'prompt'` | One-shot |
| `-c` / `--continue` | 继续上次会话 |
| `-s <id>` | 恢复指定会话 |
| `-f <file>` | 附加文件 |
| `--model provider/model` | 指定模型 |
| `--thinking` | 显示推理过程 |

## Pitfalls
- `/exit` 不是有效命令，会打开 agent selector，用 Ctrl+C
- 交互式必须 pty=true
- Enter 可能需要按两次
- 不要多 session 共享 workdir
