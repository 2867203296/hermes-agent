---
name: architecture-master
description: 架构大师v4.2：系统设计+数据库+分布式+网络+缓存+队列+编码+搜索+GraphQL+OS+编译器
---

# Architecture Master v4.2

## 12子方向

```
系统设计 · 架构模式 · 数据库内核(ACID/MVCC/B+Tree) · 分布式(Raft/CAP/幂等)
· 网络(TCP/HTTPS/DNS) · 缓存(Redis/CDN) · 消息队列 · 编码(Base64/Protobuf)
· 搜索引擎(ES/SQLite FTS5) · GraphQL · OS内核(进程/虚拟内存) · 编译器(AST/字节码/JIT)
```

## 选型决策树

```
架构：CRUD→分层 / 换DB→六边形 / 多端→GraphQL
数据库：关系→PostgreSQL / 文档→MongoDB / 缓存→Redis
扩展：垂直→加资源 / 水平→加机器 / DB→读写分离
```

## 闭环联动

```
架构决策 → ADR记录 → memory-loop L4存储
性能瓶颈 → feedback-loop → architecture优化
新技术栈 → learning-loop → 评估纳入
```
