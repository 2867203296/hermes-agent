---
name: database-internals
description: 数据库内核：ACID、事务隔离、MVCC、索引B+Tree、锁机制.
triggers:
  - 数据库 / 事务 / ACID
  - 索引 / B+Tree
  - MVCC / 隔离级别
  - 死锁 / 锁机制
---

# 数据库内核

借鉴 pingcap/awesome-database-learning (11k⭐)。

## ACID

```
Atomicity   原子性 — 事务要么全成功，要么全失败
Consistency 一致性 — 事务前后数据都满足约束
Isolation   隔离性 — 并发事务互不干扰
Durability  持久性 — 提交后数据不丢失（即使断电）
```

## 事务隔离级别

```
Read Uncommitted — 读未提交（脏读✗）
Read Committed   — 读已提交（不可重复读✗）
Repeatable Read  — 可重复读（幻读✗，MySQL默认）
Serializable     — 串行化（性能最差，无并发问题）
```

| 隔离级别 | 脏读 | 不可重复读 | 幻读 |
|---------|------|-----------|------|
| Read Uncommitted | ✗ | ✗ | ✗ |
| Read Committed | ✓ | ✗ | ✗ |
| Repeatable Read | ✓ | ✓ | ✗ |
| Serializable | ✓ | ✓ | ✓ |

## MVCC（多版本并发控制）

```
核心思想：读不阻塞写，写不阻塞读。

每个数据行有多个版本：
- 事务开始时看到的是那个时刻的快照
- 写操作创建新版本
- 旧版本在无事务引用时被清理

PostgreSQL/MySQL InnoDB 都用 MVCC。
```

## 索引

### B+Tree（最常用）
```
         [30|60]           ← 内部节点（只存key）
        /   |   \
   [10|20] [40|50] [70|80] ← 内部节点
    /  \    /  \    /  \
  [1..9] [10..19] ...      ← 叶子节点（存数据+链表连接）

查找 O(log n)，范围查询高效（叶子节点链表）。
```

### Hash 索引
```
O(1) 等值查找，但不支持范围查询。
适合：SELECT * FROM users WHERE id = 42
不适合：SELECT * FROM users WHERE id > 100
```

### 索引原则
```
✓ WHERE/JOIN/ORDER BY 列建索引
✓ 高选择性列优先
✓ 复合索引左前缀原则
✗ 不要过度索引
✗ 函数包裹索引列 → 索引失效
✗ LIKE '%xxx' 前缀模糊 → 索引失效
```

## 锁机制

```
共享锁(S)：读锁，多个事务可同时持有
排他锁(X)：写锁，只有一个事务能持有

死锁：A等B释放，B等A释放 → 数据库自动检测并回滚一方

乐观锁：先改再检查（版本号/CAS），适合冲突少的场景
悲观锁：先锁再改（SELECT FOR UPDATE），适合冲突多的场景
```

## SQL 执行顺序

```sql
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```
理解这个顺序才能写出正确的查询。
