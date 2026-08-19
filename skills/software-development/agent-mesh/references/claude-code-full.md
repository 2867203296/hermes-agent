# Claude Code 完整参考

## 安装与认证
- `npm install -g @anthropic-ai/claude-code`
- `claude auth login`（浏览器 OAuth）或 `export ANTHROPIC_API_KEY=...`

## 两种模式

### Print Mode（推荐）
`claude -p "task" --max-turns 10 --allowedTools "Read,Edit"`
- 非交互，执行完退出
- 跳过所有确认对话框
- 支持 --output-format json 结构化输出
- 支持 --json-schema 强制输出格式

### Interactive Mode（多轮交互）
需要 tmux 包装：
```
tmux new-session -d -s claude -x 140 -y 40
tmux send-keys -t claude 'cd /project && claude' Enter
tmux send-keys -t claude 'task description' Enter
tmux capture-pane -t claude -p -S -50  # 监控
```

## 关键 Flags

| Flag | 用途 |
|------|------|
| `-p` | Print mode（one-shot） |
| `--max-turns N` | 限制轮数（print mode） |
| `--allowedTools` | 白名单工具 |
| `--dangerously-skip-permissions` | 跳过权限确认 |
| `--output-format json` | JSON 输出 |
| `--model sonnet/opus/haiku` | 选模型 |
| `--continue` / `-c` | 继续上次会话 |
| `--resume <id>` | 恢复特定会话 |
| `--bare` | 跳过 hooks/plugins/MCP（CI 最快） |
| `--from-pr 42` | 审查特定 PR |

## PR Review
```bash
git diff main...feature | claude -p "Review for bugs, security, style" --max-turns 1
```

## Pitfalls
- Interactive mode 必须 tmux！不能用 pty=true 裸跑
- Trust dialog 首次需要 Enter 确认，之后缓存
- `--dangerously-skip-permissions` 的确认默认是"No"，需要 Down+Enter
- 上下文超 70% 质量开始下降，用 /compact
- 用完后 `tmux kill-session -t <name>` 清理
