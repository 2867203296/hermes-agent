---
name: compiler-basics
description: 编译原理：词法分析、语法树AST、字节码、JIT编译.
triggers:
  - 编译 / 解释器 / 字节码
  - AST / 语法树
  - JIT / 即时编译
  - lexer / parser
---

# 编译原理

## 编译流程

```
源代码 → 词法分析 → 语法分析 → 语义分析 → 中间代码 → 优化 → 目标代码

"a = 1 + 2"
  → 词法: [IDENT("a"), ASSIGN, NUM(1), PLUS, NUM(2)]
  → 语法: Assign(Var("a"), Add(Num(1), Num(2)))
  → 语义: 检查 a 是否声明过、类型是否匹配
  → 生成字节码/机器码
```

## AST（抽象语法树）

```python
import ast

code = "x = 1 + 2 * 3"
tree = ast.parse(code)

# AST 结构：
# Module
#   Assign
#     Name('x')
#     BinOp
#       Num(1)
#       Add
#       BinOp
#         Num(2)
#         Mult
#         Num(3)

# 遍历 AST
for node in ast.walk(tree):
    print(type(node).__name__)
```

## Python 字节码

```python
import dis

def add(a, b):
    return a + b

dis.dis(add)
#   LOAD_FAST    0 (a)
#   LOAD_FAST    1 (b)
#   BINARY_ADD
#   RETURN_VALUE
```

Python 源码 → AST → 字节码 → PVM（Python虚拟机）执行。

## 解释 vs 编译 vs JIT

```
解释执行（Python 默认）：
  源码 → 逐行解释执行
  慢，但启动快，开发方便

编译执行（C/C++）：
  源码 → 编译 → 机器码
  快，开发周期长（改代码要重新编译）

JIT（Java/PyPy/JavaScript V8）：
  解释执行 + 热点代码编译成机器码
  兼顾启动速度和运行速度
```

## GC（垃圾回收）

```
引用计数（Python 主要方式）：
  每个对象记"有几处引用它"
  引用计数归零 → 立刻回收
  a = []     # 引用计数=1
  b = a      # 引用计数=2
  del a      # 引用计数=1
  del b      # 引用计数=0 → 回收

标记-清除（Python 补充，处理循环引用）：
  从根对象出发标记所有可达对象
  不可达的 → 回收

分代回收：
  新对象放"年轻代"（频繁回收）
  活得久的放"老年代"（偶尔回收）
  因为大多数对象"朝生夕死"
```
