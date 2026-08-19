---
name: agent-evaluation-framework
description: Agent 评估框架 v2：自动回归测试+A/B对比+SWE-Bench实战。借鉴 OpenAI 噪声分离 + Databricks 百万行基准 + Google A2A eval
version: 2.0.0
triggers:
  - 评估 Agent 表现 / Agent 评测
  - 测试准确率 / 成功率
  - 验证改进效果
  - benchmark / 基准测试
  - A/B 测试 prompt
  - 回归测试
  - 自动评估
---

# Agent 评估框架 v2.0

v1.0：手动评估。v2.0：自动回归 + A/B 测试。

## 一、自动回归测试（v2.0 新增）

每次改配置/换模型/更新技能后，自动重跑 10 个代表性任务：

### 回归测试集

```
D:/Hermes/eval/regression/
├── L1_open_file.json       "读config.yaml，改timeout值"
├── L1_search_code.json     "搜所有含'MCP'的py文件"
├── L2_fix_bug.json         "TTS播报失败→诊断→修复→验证"
├── L2_add_feature.json     "给skill加一个triggers条目"
├── L2_research.json        "查GitHub trending AI项目，输出报告"
├── L3_refactor.json        "重构一个模块，跑测试，无回归"
├── L3_full_feature.json    "从需求到PR的完整功能"
├── L4_explore.json         "调研一个新MCP服务，写接入方案"
├── edge_empty_input.json   "边界：空输入处理"
├── edge_large_codebase.json "边界：500文件代码库搜索"
```

### 自动运行

```bash
python D:/Hermes/eval/run_regression.py --all
# 输出：8/10 PASS, 1 FAIL (L2_fix_bug: 步骤3超时), 1 SKIP
```

### 回归告警

连续 3 次失败 → 标记为 regression → 阻断后续升级直到修复

## 二、A/B 对比测试（v2.0 新增）

### 对比维度

| 对比项 | A组 | B组 | 评估指标 |
|--------|-----|-----|----------|
| 模型 | DeepSeek V4 | Opus 5 | 成功率+token成本 |
| Skill | 有 semantic-cache | 无 | 重复查询token消耗 |
| 策略 | SigMap定位 | grep定位 | 定位准确率+token |
| Prompt | 原则式(5条) | 规则式(16条) | 任务完成率 |

### A/B 测试模板

```python
# D:/Hermes/eval/ab_test.py
tasks = load_tasks("regression/*.json")
results_a = run_tasks(tasks, config="A")
results_b = run_tasks(tasks, config="B")
compare(results_a, results_b)  # 输出胜者+置信度
```

## 三、成本归因（v2.0 新增）

不只是"这次花了多少token"，而是"这笔token花在哪个阶段"：

```
任务: 查GitHub trending
├─ 搜索阶段: 1,200 token (15%)
├─ 读取阶段: 3,800 token (47%)
├─ 分析阶段: 2,100 token (26%)
└─ 输出阶段: 1,000 token (12%)
总: 8,100 token | $0.04
```

（v1.0 保留的五维评估卡、四类测试任务、评估原则不变）
