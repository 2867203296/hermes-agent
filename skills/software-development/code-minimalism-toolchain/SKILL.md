---
name: code-minimalism-toolchain
description: 代码极简主义工具链 v3：DeepSeek"少算力多产出"哲学+事前拦截+事后清理。借鉴 DeepSeek 投资者会核心战略。
version: 3.0.0
  - 代码简化 / 死代码清理 / 代码瘦身
  - 代码质量审查 / 技术债务
  - 复杂度分析 / 过度工程
  - vibe code 质量检查
  - 代码安全漏洞扫描
  - 写代码前的极简审查
---

# 代码极简主义工具链 v2

## 核心理念

**最好的代码是不存在的代码。** 每行代码都是负债——要维护、要测试、要理解、要 debug。删代码比写代码更需要勇气和工具。

## 双引擎架构：事前拦截 + 事后清理

```
写代码前（事前极简审查）
  ├─ 问自己：能不能三行搞定？
  ├─ 问自己：有没有已有的能复用？
  ├─ 问自己：这个依赖真的必须加？
  └─ 原则：能删的代码才是好代码

写代码后（事后自动清理）
  ├─ Fartrun get_unused_code → 砍死代码
  ├─ Fartrun get_complexity_report → 拆复杂函数
  ├─ Fartrun get_security_issues → 堵安全漏洞
  └─ Hermes code-quality-gates → 三道门禁
```

## GitHub 大神经验精华

### "少写代码"类（You-Dont-Need 系列，共 60k+⭐）

核心理念：**能用平台原生功能就别加依赖。**

- `you-dont-need/You-Dont-Need-JavaScript` (20.5k⭐) — CSS 能干的别用 JS
- `you-dont-need/You-Dont-Need-Lodash-Underscore` (19k⭐) — 原生数组方法替代 lodash
- `camsong/You-Dont-Need-jQuery` (20k⭐) — 原生 DOM API 替代 jQuery

### 程序员必知类

- `mtdvio/every-programmer-should-know` (100k⭐) — 每个开发者该知道的技术知识集合
- `97-things/97-things-every-programmer-should-know` (3.5k⭐) — 从业者智慧结晶，包含"代码越少越好"、"简单是终极的复杂"等原则
- `donnemartin/system-design-primer` (356k⭐) — 系统设计原则：解耦、分层、最小化依赖

### 从大神经验提炼的极简原则

1. **You-Dont-Need 原则**：任何依赖都要问"原生能不能做？"不能就跳过，能就直接用原生
2. **KISS 原则** (Keep It Simple, Stupid)：复杂是敌人，简单是朋友。代码写出来别人一眼能看懂才算及格
3. **YAGNI 原则** (You Ain't Gonna Need It)：不要为"未来可能需要"写代码，当下不需要就删
4. **删除代码的快感**：每删掉一行代码，就少一个潜在 bug，少一份维护负担
5. **单行函数**：如果一个函数能用一行写完，不要写成三行。Python 的 lambda、JS 的箭头函数都是为此而生
6. **组合优于继承**：继承是一把重锤，大多数时候一个简单的函数组合就够了
7. **显式优于隐式**：代码的行为应该在字面上读懂，不需要翻三层调用栈

## 工具链

### 主力：Vibecode-Cleaner-Fartrun（131⭐ MIT）

Rust 编译的本地扫描器，零 token 消耗，29 个 MCP 工具。

**事前用这几个：**
- `detect_project_stack` — 写之前了解项目技术栈，避免引入不兼容方案
- `get_tech_debt` — 知道哪些地方是雷区，别在上面盖新楼
- `get_module_graph` — 写新功能前了解模块依赖，避免循环依赖

**事后用这几个：**
- `get_unused_code` — 砍死代码（核心！）
- `get_complexity_report` — 找出复杂度 > 10 的函数，拆掉
- `get_security_issues` — 10 个安全模块扫描
- `get_test_coverage` — 确保改动没破坏测试
- `generate_health_report` — 生成报告喂给 AI 自动修复

### 配套：fable-soul（66⭐）

编码 Agent 判断层，让 AI 写代码之前先想、再验证、再输出。不是写更多代码，是写之前多想想。

### 已有：Hermes code-quality-gates

三道门禁串成流水线：安全审查 → 预提交验证 → 简化清理。

## 接入 Hermes

### Fartrun MCP
```yaml
mcp_servers:
  fartrun:
    command: "fartrun-mcp"
```

### 极简审查提示词模板

每次写代码时自动注入：
```
写代码前问自己三个问题：
1. 这个功能能不能用已有的代码实现？（查项目现有工具函数）
2. 这个函数能不能用 3 行以内写完？（超过就考虑拆分）
3. 这个依赖真的必须加吗？（原生能不能做？）

写完代码后自动跑：
1. get_unused_code → 有没有新引入的死代码？
2. get_complexity_report → 圈复杂度超了吗？
3. get_security_issues → 有没有引入安全漏洞？
```

## 极简编码铁律（7 条）

1. **死代码是敌人**：不运行的代码、不可达分支、未使用导入，立刻删
2. **复杂度是债务**：圈复杂度 > 10 考虑拆分，> 15 必须拆分
3. **依赖是包袱**：每加一个依赖就是签了一份维护合同，优先原生
4. **注释是道歉**：需要长注释的代码通常写得太复杂，重构它
5. **300 行红线**：文件超过 300 行就该拆了
6. **3 行原则**：能用 3 行就别写 10 行，能用 1 行就别写 3 行
7. **删比改好**：改了还有旧逻辑残留，删了干干净净从头写

## DeepSeek 极简哲学（v3.0 新增）

梁文锋投资者会核心观点映射到代码层面：

| DeepSeek 哲学 | 代码映射 |
|---------------|----------|
| "十分之一算力做同样的事" | 十分之一代码实现同样功能 |
| "不用的依赖就是负债" | 没调用的 import 就是死代码 |
| "简单方案优于复杂方案" | if-else 能搞定的不用设计模式 |
| "放弃 NVIDIA 生态" | 放弃重型框架，回归标准库 |
| "做得少但做得好" | 3 个高质量函数 > 30 个半成品函数 |

### 写代码前问自己（DeepSeek 版）

```
1. 这个功能的核心是什么？（剥掉所有装饰）
2. 最少需要几行代码？（目标 < 30 行）
3. 有没有更简单的方式？（标准库 + 原生 API > 第三方库）
4. 删掉什么能让它更好？（减法是最高级的优化）
```

## 参考

- Fartrun：https://github.com/ChuprinaDaria/Vibecode-Cleaner-Fartrun
- You-Dont-Need 系列：https://github.com/you-dont-need
- every-programmer-should-know：https://github.com/mtdvio/every-programmer-should-know
- 97-things：https://github.com/97-things/97-things-every-programmer-should-know
- fable-soul：https://github.com/akseolabs-seo/fable-soul
