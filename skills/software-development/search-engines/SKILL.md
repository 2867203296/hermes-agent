---
name: search-engines
description: 搜索引擎：Elasticsearch、倒排索引、全文搜索、分词.
triggers:
  - 搜索 / Elasticsearch
  - 全文搜索 / 倒排索引
  - 分词 / 模糊搜索
---

# 搜索引擎

## 倒排索引（核心原理）

```
正排：文档 → 词
倒排：词   → 文档列表

文档1: "Python Agent 开发"
文档2: "Python 性能优化"
文档3: "Agent 安全治理"

倒排索引：
Python → [1, 2]
Agent  → [1, 3]
开发   → [1]
性能   → [2]
优化   → [2]
安全   → [3]
治理   → [3]

搜索"Python Agent" → 文档1
```

## 分词

```
英文分词：按空格+标点（天然好分）
中文分词：需要分词器（jieba/ik）

"Python Agent 开发指南"
→ Python / Agent / 开发 / 指南

难点：
- "南京市长江大桥" → 南京市/长江大桥 还是 南京/市长/江大桥？
- 新词识别："鸿蒙"、"即梦"
```

## 相关性排序

```
TF-IDF：词频 × 逆文档频率
  一个词在文档中出现多 → 重要
  一个词在很多文档中都出现 → 不重要（"的"、"是"）

BM25：TF-IDF 的升级版，Elasticsearch 默认使用
```

## Elasticsearch 实战

```python
from elasticsearch import Elasticsearch
es = Elasticsearch("http://localhost:9200")

# 索引文档
es.index(index="articles", id=1, body={
    "title": "Python Agent 开发指南",
    "content": "本文介绍如何用 Python 开发 AI Agent...",
    "tags": ["python", "agent"],
    "created_at": "2026-07-30"
})

# 全文搜索
es.search(index="articles", body={
    "query": {
        "multi_match": {
            "query": "Agent 开发",
            "fields": ["title^2", "content"]  # title权重2倍
        }
    }
})

# 过滤 + 搜索
es.search(index="articles", body={
    "query": {
        "bool": {
            "must": [{"match": {"content": "Agent"}}],
            "filter": [{"term": {"tags": "python"}}]
        }
    }
})
```

## SQLite FTS5（轻量替代，无需装ES）

```sql
CREATE VIRTUAL TABLE articles_fts USING fts5(title, content);
INSERT INTO articles_fts VALUES('Python Agent', '开发指南...');
SELECT * FROM articles_fts WHERE articles_fts MATCH 'Agent';
```

适合：小项目、本地搜索、Hermes 知识库搜索。

## 选型

```
ES：   大项目、复杂搜索、聚合分析（需Java环境）
Meilisearch：轻量、Rust写的、开箱即用
Typesense：比 Meilisearch 更快
SQLite FTS5：零依赖、嵌入式、轻量搜索
```
