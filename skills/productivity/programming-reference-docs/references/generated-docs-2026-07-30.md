# 已生成的速成文档清单

## 2026-07-30 产出

所有文档位于 `D:\Hermes\Workspace\`：

| 文件 | 大小 | 内容概要 |
|------|------|---------|
| AI Agent 完全入门指南.docx | 42K | AI→LLM→Agent→搭建→框架对比→评测→安全 |
| Python速成复习.docx | 41K | 基础→OOP→async→类型注解→pytest→常见坑 |
| C_C++速成复习.docx | 41K | 指针→内存→STL→模板→Move→const→CMake→多线程→UB |
| Java速成复习.docx | 41K | OOP→集合→Stream→异常→泛型→多线程→SpringBoot→设计模式 |
| 数据结构与算法速成复习.docx | 41K | 复杂度→8结构→图算法→DP→回溯→字符串→滑动窗口→位运算 |

## 文档结构模板

每份文档遵循：
1. 封面（标题+副标题+日期）
2. 第一部分：是什么（30秒回顾）
3. 第二部分：基础语法速查（最常用80%）
4. 第三/四部分：进阶内容
5. 最后：常见坑/速查表/附录

## 样式参数

```python
from docx.shared import Pt, RGBColor
# 正文字体
style.font.name = 'Consolas'
style.font.size = Pt(10)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.3
# 标题
heading.font.name = '微软雅黑'
heading.font.color.rgb = RGBColor(0x1a, 0x56, 0xdb)
# 封面标题
title.font.size = Pt(26)
title.font.bold = True
```
