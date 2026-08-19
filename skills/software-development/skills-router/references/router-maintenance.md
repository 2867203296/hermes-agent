# Skills Router 维护指南

## 批量更新路由规则

patch 工具在处理 SKILL.md 时会检查 YAML frontmatter 结构，导致对 body 内容的修改被误判为"破坏 frontmatter"。因此更新路由规则时推荐用 `execute_code`：

```python
from hermes_tools import read_file, write_file
r = read_file("D:/Hermes/skills/software-development/skills-router/SKILL.md", limit=500)
c = r["content"]
c = c.replace("old route line", "new route line")
write_file("D:/Hermes/skills/software-development/skills-router/SKILL.md", c)
```

## 路由格式

每条路由一行：
```
keyword1, "keyword2", keyword3 → skill-name (说明)
```

Key points:
- 逗号分隔多个触发词
- 中文关键词用引号包裹防止转义问题
- 箭头 `→` 后跟技能名
- 括号内简短说明（可选）

## 与知识图谱同步

更新 router 后必须同步更新知识图谱：
1. `00-技能图谱总索引.md` — 更新技能数和变更记录
2. 对应的领域中枢节点 — 更新技能表和计数
3. 运行 `track.py task "描述"` 更新会话状态
