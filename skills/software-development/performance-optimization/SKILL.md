---
name: performance-optimization
description: 性能优化：Python/数据库/SQL/缓存/瓶颈定位。
triggers:
  - 性能优化 / 慢查询
  - profiling / 瓶颈
  - SQL 优化
  - 缓存策略
---

# 性能优化实战

## 优化方法论

```
测量 → 定位瓶颈 → 优化最慢的20% → 再测量 → 重复
```

**核心原则：不要猜，先测量。优化没有瓶颈的代码是浪费时间。**

## Python 性能分析

### cProfile（内置）
```python
import cProfile
cProfile.run('my_slow_function()')

# 输出：每个函数调用次数、总时间、平均时间
```

### 快速定位
```python
import time

def timer(func):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__}: {elapsed:.4f}s")
        return result
    return wrapper
```

### 内存分析
```bash
pip install memory-profiler
python -m memory_profiler script.py
```

## Python 常见优化

| 问题 | 优化 |
|------|------|
| 列表查找 O(n) | 改用 set O(1) |
| 字符串拼接循环 | 用 list + join |
| 大列表推导 | 改用生成器（节省内存）|
| 重复计算 | 用 lru_cache |
| 嵌套循环 | 用 itertools.product |
| JSON 大文件 | 用 ijson 流式解析 |
| 阻塞 IO | 用 async/await |
| CPU 密集 | 用 multiprocessing |

```python
# set 替代 list 查找
slow:  if item in long_list:     # O(n)
fast:  if item in long_set:      # O(1)

# 生成器替代列表（省内存）
slow:  sum([x*2 for x in range(1000000)])  # 先创建百万列表
fast:  sum(x*2 for x in range(1000000))     # 边算边加

# lru_cache 缓存重复结果
from functools import lru_cache
@lru_cache(maxsize=128)
def fib(n):
    return n if n < 2 else fib(n-1) + fib(n-2)
```

## SQL 优化

### 慢查询定位
```sql
-- PostgreSQL
SELECT query, calls, mean_time, total_time
FROM pg_stat_statements
ORDER BY total_time DESC LIMIT 10;
```

### 索引原则
```sql
-- 索引 = 书的目录，没索引 = 逐页翻书
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_order_user_date ON orders(user_id, created_at);

-- 原则：
-- 1. WHERE/JOIN/ORDER BY 的列建索引
-- 2. 高选择性列优先（性别=低选择性，邮箱=高选择性）
-- 3. 复合索引左前缀原则
-- 4. 不要过度索引（写操作变慢）
```

### 查询优化
```sql
-- ✗ SELECT *（取不需要的列）
-- ✓ SELECT id, name, email
-- ✗ WHERE YEAR(created_at) = 2026  （函数导致索引失效）
-- ✓ WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'
-- ✗ WHERE name LIKE '%鑫'     （前缀模糊无法用索引）
-- ✓ WHERE name LIKE '郑%'     （前缀匹配可用索引）
```

## 缓存策略

```
请求 → 应用缓存(内存/Redis) → 数据库
        命中直接返回 ↑      未命中查库并回写 ↑
```

### Redis 缓存模板
```python
import redis, json
r = redis.Redis()

def get_user(user_id):
    cache_key = f"user:{user_id}"
    cached = r.get(cache_key)
    if cached:
        return json.loads(cached)
    user = db.query(User).get(user_id)
    r.setex(cache_key, 3600, json.dumps(user))  # 缓存1小时
    return user
```

## 性能指标

| 指标 | 目标 |
|------|------|
| API 响应时间 | < 200ms (P95) |
| 数据库查询 | < 10ms |
| 首页加载 | < 2s |
| 内存使用 | < 80% |
| CPU 使用 | < 70% |
