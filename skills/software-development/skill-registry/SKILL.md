---
name: skill-registry
description: 本地技能注册中心。受 Observal 启发，扫描/搜索/统计 Hermes 所有技能。
triggers:
  - 搜技能
  - 技能列表
  - 技能统计
  - skill registry
  - 有哪些技能
---

# Skill Registry

## 概述

受 Observal (2190⭐) 设计启发，轻量本地技能注册中心。零依赖，JSON 索引。

## 用法

```bash
PY="D:/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe"
REG="D:/Hermes/scripts/skill_registry.py"

# 扫描重建索引（新增技能后执行）
$PY $REG scan

# 按关键词搜索
$PY $REG search "token"

# 查看使用统计
$PY $REG stats

# 按分类浏览
$PY $REG list mcp
```

## 索引文件

`D:/Hermes/knowledge-base/技能图谱/skill_index.json`

## 注意

新增或修改技能后需重新 scan 才能搜索到。
文件修改时间 (mtime) 可用于检测过期索引。
