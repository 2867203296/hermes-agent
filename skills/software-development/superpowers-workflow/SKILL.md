---
name: superpowers-workflow
description: "全自动开发流水线：需求澄清→规范→设计→拆任务→子Agent并行实现→审查→测试→合并。借鉴 obra/superpowers 的 Subagent-Driven Development 模式。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
triggers:
  - "build"
  - "develop"
  - "implement"
  - "feature"
  - "new feature"
  - "做功能"
  - "开发"
  - "实现"
  - "workflow"
  - "pipeline"
  - "全流程"
  - "superpowers"
  - "auto develop"
---

# Superpowers Workflow — 全自动开发流水线

借鉴 obra/superpowers（★240k）的核心模式：**别上来就写代码，先定规范再做**。

## 核心理念

```
用户一句话 → 规范澄清 → 架构设计 → 任务拆分 → 子Agent并行 → 自动审查 → 测试 → 合并
```

每一步都有明确产出物，不跳步，不猜测。

---

## Phase 0: 需求澄清（2 分钟）

**目标**：把用户的一句话变成可执行的规范。

### 触发条件
用户说"做 XX 功能"、"实现 XX"、"开发 XX"时，不要直接写代码。

### 执行步骤

1. **理解意图**：用 `clarify` 问 2-3 个关键问题（不多问，聚焦核心歧义）
   - 这个功能给谁用？
   - 核心交互流程是什么？
   - 有什么边界约束？（性能/兼容性/依赖）

2. **产出规范卡片**（用户确认后）：
```
## 功能规范：{功能名}
- **目标用户**：{who}
- **核心流程**：{步骤 1→2→3}
- **输入/输出**：{in}/{out}
- **边界条件**：{约束}
- **不做什么**：{明确排除}
```

---

## Phase 1: 架构设计（5 分钟）

**目标**：定技术方案，不动代码。

### 执行步骤

1. **加载 `plan` 技能** → 生成实现计划
2. **确定影响范围**：
   ```bash
   # 用 repomap 了解现有结构
   skill_view("repomap")  → 生成代码地图
   ```
3. **产出架构卡片**：
```
## 架构设计：{功能名}
- **新增文件**：path/to/new.py（职责）
- **修改文件**：path/to/old.py（改动点）
- **数据流**：A → B → C
- **技术选型**：{库/框架}
- **风险点**：{可能踩的坑}
```

---

## Phase 2: 任务拆分（3 分钟）

**目标**：把一个功能拆成 2-5 个独立子任务，能并行就并行。

### 拆分原则
- 每个任务**独立可测**（有自己的输入输出）
- 有依赖的串行，无依赖的并行
- 每个任务估计 ≤ 30 分钟

### 产出任务卡片：

```
## 任务拆分：{功能名}

### Task 1: {任务名} [可并行]
- 文件：path/to/file.py
- 产出：{具体产出物}
- 依赖：无

### Task 2: {任务名} [可并行]
- 文件：path/to/file.py
- 产出：{具体产出物}
- 依赖：无

### Task 3: {任务名} [依赖 Task 1]
- 文件：path/to/file.py
- 产出：{具体产出物}
- 依赖：Task 1

### Task 4: 测试 [依赖 Task 1-3]
- 文件：tests/
- 产出：单元测试 + 集成测试
- 依赖：Task 1, 2, 3
```

---

## Phase 3: 子 Agent 并行实现（10-30 分钟）

**目标**：派子 Agent 并行干活，你当监工。

### 执行步骤

1. **并行派发无依赖任务**：
```
delegate_task(tasks=[
  {"goal": "Task 1: ...", "context": "项目路径 D:\Hermes\Workspace\xxx，文件 path/to/file.py，规范: ..."},
  {"goal": "Task 2: ...", "context": "项目路径 D:\Hermes\Workspace\xxx，文件 path/to/file.py，规范: ..."}
])
```

2. **等待完成后派发依赖任务**：
```
delegate_task(goal="Task 3: ...", context="Task 1 已完成（产出: xxx），现在需要...")
```

3. **最后派发测试任务**：
```
delegate_task(goal="Task 4: 写测试", context="所有代码已完成，文件列表: ..., 需要覆盖: happy path + edge cases")
```

### 监工职责
- 子 Agent 返回结果后，快速验证产出物是否存在
- 如果子 Agent 失败，分析原因后重试（最多 2 次）或自己接手
- 用 `read_file` 抽查关键文件确保质量

---

## Phase 4: 自动审查（5 分钟）

**目标**：合并前自动检查代码质量。

### 执行步骤

1. **加载审查技能**：
```
skill_view("requesting-code-review")
```

2. **安全检查**：
```bash
# 扫描硬编码密钥、SQL注入、XSS
git diff main...HEAD | grep -in "password\|secret\|api_key\|token.*=\|private_key"
git diff main...HEAD | grep -n "TODO\|FIXME\|console.log\|print("
```

3. **代码风格**：
```bash
# 如果有 linter
ruff check . 2>&1 | head -20
```

4. **产出审查报告**：
```
## 审查结果
### 通过 ✓
- {通过项}
### 需修复 ✗
- {问题及修复建议}
### 建议
- {改进建议}
```

---

## Phase 5: 测试验证（5 分钟）

**目标**：跑测试确保没坏。

### 执行步骤

1. **运行测试**：
```bash
# Python 项目
python -m pytest tests/ -v --tb=short 2>&1 | tail -30

# 或项目自定义命令
make test
```

2. **如果测试失败**：
   - 读失败日志 → 定位问题 → 修复 → 重跑（最多 3 轮）
   - 3 轮还失败 → 报告用户，不要死循环

3. **产出测试报告**：
```
## 测试结果
- 通过: X, 失败: Y, 跳过: Z
- 覆盖率: XX%
```

---

## Phase 6: 提交合并（2 分钟）

**目标**：代码进仓库。

### 执行步骤

1. **提交**（Conventional Commits）：
```bash
git add .
git commit -m "feat: {功能描述}

- {子任务1摘要}
- {子任务2摘要}
- {子任务3摘要}

Closes #{issue号}"
```

2. **创建 PR**（如果有远程仓库）：
```bash
git push -u origin HEAD
gh pr create --title "feat: {功能}" --body "{规范+设计+测试结果摘要}"
```

---

## 快速模式（小功能）

如果功能很小（单文件改动、简单修复），跳过 Phase 1-2，直接：

```
Phase 0 澄清 → Phase 3 自己写（不派子Agent）→ Phase 4 自查 → Phase 5 跑测 → Phase 6 提交
```

---

## 关键原则

1. **永远先问清楚再动手** — Phase 0 不能跳过
2. **能并行就并行** — 子 Agent 是你的放大器
3. **子 Agent 的产出必须验证** — 不能盲目信任，抽查文件
4. **测试不过不合并** — Phase 5 是硬门禁
5. **3 次重试上限** — 无论哪个阶段，失败 3 次就停下来问用户

## 参考来源

- obra/superpowers（★240k）：Subagent-Driven Development 流程
- ECC Agent Harness：验证循环 + 安全护栏
- Hermes 已有技能：plan、repomap、delegate_task、requesting-code-review、test-driven-development
- `references/cron-automation.md` — 脚本完成后设 cron 定时执行的模板和陷阱

## 相关技能

- [[01-开发流水线]] — 知识图谱中枢
- `plan` — 项目规划
- `repomap` — 代码地图
- `requesting-code-review` — 代码审查
- `test-driven-development` — TDD
- `github-workflow` — GitHub 操作
