---
name: code-quality-gates
description: 代码质量三道门禁：安全审查 → 预提交验证 → 简化清理——提交前一条龙自动化
version: 2.0.0
triggers:
  - 代码审查
  - 安全审计
  - 简化代码
  - 提交前检查
  - 代码清理
  - security scan
  - simplify code
  - pre-commit
---

# Code Quality Gates — 代码质量三道门禁

合并安全审查 + 预提交验证 + 并行简化，提交前自动化三道关卡。

## 快速决策

```
写完代码 → 准备提交：
  │
  ├─ Gate 1: Security Scan（安全扫描）
  │    硬编码密钥、SQL注入、XSS、shell注入
  │    发现问题 → 修复 → 重新扫描
  │    通过 → Gate 2
  │
  ├─ Gate 2: Pre-Commit Review（预提交审查）
  │    静态扫描 + 独立 reviewer 子Agent + 测试基线
  │    全部通过 → Gate 3 或直接提交
  │    失败 → Auto-fix（最多2次）→ 仍失败则告用户
  │
  └─ Gate 3: Simplify（简化清理，选做）
       三 reviewer 并行：复用 / 质量 / 效率
       按风险分三级：SAFE 自动应用 | CAREFUL 验证后应用 | RISKY 人工审查
```

## Gate 1: 安全扫描

扫描新增代码行，自动标记：

- 硬编码密钥：`api_key|secret|password|token = "..."长度≥6`
- Shell 注入：`os.system()` + `subprocess shell=True`
- SQL 注入：字符串格式化 SQL
- XSS：`innerHTML` 直接赋值
- 危险反序列化：`pickle.loads()`、`eval()`

## Gate 2: 预提交验证

### 流程

1. 获取 diff（`git diff --cached`）
2. 静态安全扫描（同 Gate 1）
3. 基线测试（stash → test → pop，只看新增失败）
4. 独立 reviewer 子 Agent（fail-closed：有任何安全问题或逻辑错误则 fail）
5. Auto-fix 循环（最多 2 次）
6. 通过后 `git commit -m "[verified] description"`

### 关键原则

- 独立 reviewer 不共享实现者上下文
- Fail-closed：无法解析响应 = fail
- 最多 2 次自动修复循环
- `[verified]` 前缀标记独立审查通过

## Gate 3: 简化清理

三个 reviewer 并行审查同一 diff：

| Reviewer | 关注 | 工具 |
|----------|------|------|
| Reuse（复用） | 重复实现已有功能 | search_files, grep |
| Quality（质量） | 冗余状态、参数膨胀、复制粘贴、AI slop | search_files, git blame |
| Efficiency（效率） | 冗余计算、N+1、内存泄漏、静默吞错 | terminal, file |

### 风险分三级

- **SAFE**：不影响行为（未用导入、注释代码、透传包装）→ 自动应用
- **CAREFUL**：改进但不变语义（重命名局部变量、提取辅助函数）→ 验证后应用
- **RISKY**：可能变行为（N+1 重构、公共 API 改名）→ 仅标记，人工审查

## 破坏性操作防护

执行前确认：`rm -rf`、`git push --force`、`DROP TABLE`、`docker system prune`、`chmod 777`、`--no-verify`

三种模式：Careful（询问确认）、Freeze（锁定目录）、Guard（两者同时）

## 常用安全模式速查

```python
# SQL注入 ← 字符串拼接
cursor.execute(f"SELECT * FROM users WHERE id = {uid}")   # ❌
cursor.execute("SELECT * FROM users WHERE id = ?", (uid,)) # ✅

# Shell注入 ← os.system
os.system(f"ls {user_input}")           # ❌
subprocess.run(["ls", user_input])       # ✅
```

```javascript
// XSS
element.innerHTML = userInput;    // ❌
element.textContent = userInput;  // ✅
```
