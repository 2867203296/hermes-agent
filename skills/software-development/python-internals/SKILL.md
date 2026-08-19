---
name: python-internals
description: Python内部：GIL原理、引用计数、内存管理、__slots__优化.
triggers:
  - Python 内部 / GIL / 底层
  - 引用计数 / 内存
  - __slots__ / 优化
  - C扩展 / Cython
---

# Python 内部机制

## GIL（全局解释器锁）

```
GIL 是 Python 最被误解的特性。

真相：
- Python 同一时刻只有一个线程执行 Python 字节码
- 所以多线程不能利用多核做 CPU 密集型计算

但这不意味着多线程没用：
✓ IO密集型任务（网络请求、文件读写）→ 多线程有效
  （线程在等 IO 时会释放 GIL）
✗ CPU密集型任务（计算、图像处理）→ 用多进程

为什么有 GIL？
- 保护 CPython 内部数据结构（引用计数等）
- 去掉 GIL 会让单线程性能大幅下降
- Python 3.13 开始有实验性的 free-threaded 模式
```

## 引用计数

```python
import sys

a = []
sys.getrefcount(a)  # 2（a 自己 + getrefcount 参数）

b = a               # 引用计数 +1 → 3
del b               # 引用计数 -1 → 2
# a离开作用域 → 引用计数 -1 → 1
# ① → 0 → 立即回收

# 循环引用问题
a = []; b = []
a.append(b); b.append(a)  # 互相引用
del a; del b               # 引用计数不会归零！
# → 标记-清除 GC 定期处理
```

## `__slots__` 优化

```python
# 普通类：每个实例有 __dict__（字典存属性）
class Normal:
    def __init__(self, x, y):
        self.x = x
        self.y = y

# __slots__：禁止动态添加属性，省内存（～50%）
class Optimized:
    __slots__ = ('x', 'y')
    def __init__(self, x, y):
        self.x = x
        self.y = y

# 创建 100 万个实例：
# Normal:    ~150MB
# Optimized: ~80MB（省了将近一半）
```

## 内存管理

```
Python 的内存分三层：

1. 引用计数（最快，处理大多数情况）
2. 分代 GC（处理循环引用）
   第0代：新对象，频繁检查
   第1代：活过一轮的
   第2代：活得最久的，很少检查
3. 内存池（小对象优化）
   小对象（<512B）用内存池，不频繁 malloc/free
```

## 常用优化技巧

```python
# 1. 局部变量比全局快（LOAD_FAST vs LOAD_GLOBAL）
def fast():
    x = 42  # 局部
def slow():
    global x; x = 42  # 全局

# 2. 列表推导比 for+append 快
fast: [x*2 for x in range(1000)]
slow: result = []; [result.append(x*2) for x in range(1000)]

# 3. 集合查找 O(1) vs 列表查找 O(n)
fast: if x in set_data
slow: if x in list_data

# 4. join 比 + 拼接字符串
fast: "".join(strings)
slow: s = ""; [s := s + x for x in strings]
```
