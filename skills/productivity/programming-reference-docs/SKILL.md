---
name: programming-reference-docs
description: 编程速成文档生成：python-docx写Word，代码+注释风格，简明语言.
triggers:
  - 写编程教程/复习文档
  - 生成速成手册/cheatsheet
  - 编程知识整理成Word
  - 学过但忘了需要复习资料
  - 教育文档/入门指南
---

# 编程速成文档生成器

## 概述

用户（郑鑫）学过编程但忘了，需要快速复习。本技能定义生成这类文档的标准流程和格式。

## 文档格式标准

### 样式规范
- 代码字体：Consolas 10pt
- 标题字体：微软雅黑，蓝色(#1a56db)
- 行距：1.3倍，段后4pt
- 无表格、无反引号在正文中（代码用独立段落）

### 内容风格
- 先给结论，再解释。不铺垫。
- 代码自带注释，`#` 或 `//` 标注要点
- 面试重点标"面试必考""面试高频"
- 对比表格只在必要时用
- 关键公式/模式给一眼能看懂的速查格式

### 文档结构
```
封面（标题 + 副标题 + 日期）
目录（可选，长文档加）
第一部分：该语言/领域的核心概念（30秒回顾）
第二部分：基础语法速查（最常用80%的内容）
第三部分：进阶内容（面试常考 + 实际常用）
第四部分：常见坑与最佳实践
附录：速查表
```

## 创建流程

### 1. 先搜资料
用 execute_code + urllib 从 GitHub/官方文档搜参考内容。
关键词模式：`{topic} cheatsheet`、`{topic} quick reference`

### 2. 用 python-docx 生成
```python
from docx import Document
from docx.shared import Pt, RGBColor

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Consolas'
style.font.size = Pt(10)
```

### 3. 保存位置
所有产出文件放 `D:\Hermes\Workspace\`，文件名用中文描述。
不放桌面，不放 D:\Hermes\ 根目录。

## 已验证的文档模板

### Python 速成复习
变量→函数→OOP→async→类型注解→pytest→常见坑

### C/C++ 速成复习  
指针→内存→结构体→C++类→STL→模板→Move→const→CMake→多线程→UB

### Java 速成复习
基础→OOP→集合→Stream→异常→泛型→多线程→Spring Boot→Maven→设计模式

### 数据结构与算法
复杂度→8种结构→排序→图算法→DP→回溯→字符串→滑动窗口→位运算

### AI Agent 入门指南
AI基础→LLM→Agent核心→架构模式→搭建Agent→框架对比→评测→安全

## 注意事项

- 用户电脑有 python-docx（已验证可用）
- 代码示例要能直接跑（Python）或语法正确（C/Java）
- 每个知识点给一个最简例子，不要堆砌
- 用户学过但忘了 → 重点唤醒记忆，不是从零教学
- 不要用表格做大量对比（Word 表格渲染差），用文字描述+代码
