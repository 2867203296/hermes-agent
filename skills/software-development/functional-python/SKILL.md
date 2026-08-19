---
name: functional-python
description: Python函数式编程：map/filter/reduce、lambda、偏函数、不可变性.
triggers:
  - 函数式编程 / functional
  - map / filter / reduce
  - lambda / 闭包
  - 不可变 / immutable
---

# Python 函数式编程

借鉴 functional-programming-jargon (19k⭐)。

## 核心概念

```
函数式编程 = 用函数组合来解决问题，避免副作用和可变状态
```

## map / filter / reduce

```python
nums = [1, 2, 3, 4, 5]

# map：对每个元素应用函数
list(map(lambda x: x*2, nums))       # [2, 4, 6, 8, 10]
[x*2 for x in nums]                  # 列表推导更 Pythonic

# filter：保留满足条件的元素
list(filter(lambda x: x>2, nums))    # [3, 4, 5]
[x for x in nums if x > 2]           # 列表推导更 Pythonic

# reduce：累积计算（需 import）
from functools import reduce
reduce(lambda a, b: a+b, nums)       # 15
sum(nums)                            # 直接用 sum
```

## 高阶函数

```python
# 函数作为参数
def apply(func, value):
    return func(value)

apply(str.upper, "hello")  # "HELLO"

# 函数作为返回值（闭包）
def make_multiplier(n):
    return lambda x: x * n

double = make_multiplier(2)
double(5)  # 10
```

## functools 利器

```python
from functools import lru_cache, partial, reduce

# lru_cache：缓存函数结果（避免重复计算）
@lru_cache(maxsize=128)
def fib(n):
    return n if n < 2 else fib(n-1) + fib(n-2)

# partial：固定部分参数
def power(base, exp):
    return base ** exp

square = partial(power, exp=2)
square(5)  # 25
cube = partial(power, exp=3)
cube(5)    # 125
```

## itertools（迭代器瑞士军刀）

```python
from itertools import chain, cycle, groupby, product, combinations

chain([1,2], [3,4])           # 1,2,3,4（拼接）
product("AB", "12")            # A1,A2,B1,B2（笛卡尔积）
combinations("ABC", 2)         # AB,AC,BC（组合）
groupby("aaabb")               # 分组相邻相同元素
```

## 不可变性

```python
# 不可变类型：int, float, str, tuple, frozenset
# 可变类型：list, dict, set

# 用 tuple 代替 list
point = (10, 20)  # 不能改

# 用 dataclass(frozen=True)
from dataclasses import dataclass
@dataclass(frozen=True)
class Point:
    x: int
    y: int

# 复制而非修改
old = [1, 2, 3]
new = [*old, 4]    # [1,2,3,4]（不修改 old）
```

## 纯函数 vs 副作用

```python
# ✗ 副作用：修改了外部状态
total = 0
def add_to_total(n):
    global total
    total += n

# ✓ 纯函数：相同输入永远相同输出
def add(a, b):
    return a + b
```

## 函数组合

```python
def compose(f, g):
    return lambda x: f(g(x))

add_one = lambda x: x + 1
double = lambda x: x * 2

add_one_then_double = compose(double, add_one)
add_one_then_double(5)  # 12 → (5+1)*2
```

## 什么时候用/不用

```
✓ 数据处理流水线（ETL、数据分析）
✓ 无状态计算
✓ 需要缓存/并行化的场景
✗ 需要大量状态管理的场景
✗ 性能极致要求（生成器可能更优）
```
