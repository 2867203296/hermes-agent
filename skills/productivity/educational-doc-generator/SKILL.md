---
name: educational-doc-generator
description: 生成教育类Word文档：复习手册、入门指南、速查表。代码+讲解混合.
triggers:
  - 生成复习文档
  - 写入门指南/速查手册
  - 整理成 Word 文档
  - 帮我整理 XX 知识
  - 出教程/学习资料
---

# 教育文档生成器

## 概述

用 python-docx 生成结构化、代码+讲解混合的教育类 Word 文档。
适合"学过但忘了需要复习"的场景——代码为主、讲解为辅、有目录、有面试标记。

## 文档结构模板

```
封面 → 目录 → 概念解释(30秒回顾) → 核心语法速查 → 进阶部分 → 实战/刷题路线 → 附录
```

## 样式规范

- 标题：微软雅黑，蓝色(#1a56db)
- 正文代码：Consolas 10pt，行距1.3
- 关键信息用加粗/表格突出
- 每节不超过一页，方便扫读
- 代码块用等宽字体，带注释

## python-docx 快速模板

```python
from docx import Document
from docx.shared import Pt, RGBColor

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Consolas'
style.font.size = Pt(10)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.3

# 标题
heading = doc.styles['Heading 1']
heading.font.name = '微软雅黑'
heading.font.color.rgb = RGBColor(0x1a, 0x56, 0xdb)

# 封面
doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = 1  # 居中
run = title.add_run('文档标题')
run.font.size = Pt(26)
run.font.bold = True

# 代码段落
doc.add_paragraph(
    '# 这是代码\n'
    'def hello():\n'
    '    print("Hello")\n'
)

# 表格
table = doc.add_table(rows=1, cols=2)
table.style = 'Light Grid Accent 1'
table.rows[0].cells[0].text = '列1'
table.rows[0].cells[1].text = '列2'

doc.save('output.docx')
```

## 文件保存位置（铁律）

所有生成的文档放在 `D:\Hermes\` 下，**不主动放桌面**。
除非用户明确说"放桌面"。

```python
output_path = r"D:\Hermes\文档名.docx"
doc.save(output_path)
```

## 编程语言复习文档要点

1. 开头 30 秒回顾：语言是什么、最大特点、与相近语言的对比
2. 核心语法速查：变量→条件→循环→函数→常用操作（用代码说话）
3. 内存/编译模型（C/C++/Java 必讲）
4. 面试高频标记（如"面试必考""面试核心"）
5. 常用库/框架速查
6. 本地环境路径（帮助用户回忆自己电脑上的工具在哪）

## 数据结构与算法文档要点

1. 复杂度分析放最前面（大O速查表）
2. 每种数据结构一句话定义 + 操作复杂度 + 经典题
3. 算法部分：排序→搜索→DP→回溯→贪心
4. 关键代码必须给（反转链表、二分查找、DFS/BFS 模板）
5. 附刷题路线（三阶段，从易到难）

## 已知坑

- python-docx 不支持 markdown，需要手动调用 add_paragraph/add_heading/add_table
- 中文字体要设 '微软雅黑'，等宽字体设 'Consolas'
- 大文档用 execute_code 生成，不用手写 write_file（代码太长）
- 保存路径用原始字符串 r"D:\Hermes\..."
