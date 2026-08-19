# Cron 自动化部署模式

脚本开发完成后，常需要设 cron job 定期执行。以下是关键模式：

## 核心原则：自包含

Cron job 运行在独立会话中，**没有当前 chat 的环境变量和 Shell 状态**。必须把所有路径写死。

## 标准模板

```python
# cronjob create 示例

name: "my-auto-task"
schedule: "every 10 days"
enabled_toolsets: ["terminal"]   # 脚本任务只需 terminal
prompt: |
  用以下命令执行脚本：

  /d/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe D:/Hermes/scripts/my_script.py

  直接执行，报告结果。
```

## 关键点

1. **Python 路径必须绝对** — `python` / `python3` 在 cron 环境里大概率找不到
2. **enabled_toolsets 精简** — 脚本任务只开 `["terminal"]`，省 token
3. **prompt 要包含完整命令** — 不要假设子 Agent 知道脚本在哪
4. **Git Bash 路径格式** — `/d/path/` 和 `D:/path/` 混用没问题，但解释器路径用 `/d/...` 更稳

## 常见陷阱

- ❌ `python script.py` — cron 环境里 `python` 命令不存在
- ❌ `--dry-run` 写在 prompt 里忘记去掉 — 跑了一个月什么都没删
- ❌ `enabled_toolsets` 没设 — 默认加载全部工具，浪费 token
