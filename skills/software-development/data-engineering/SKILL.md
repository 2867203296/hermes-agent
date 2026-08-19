---
name: data-engineering
description: 数据处理：ETL流水线、Pandas速查、大文件处理、流式读取.
triggers:
  - 数据处理 / ETL
  - Pandas / 大数据
  - CSV / JSON 大文件
  - 流式处理
---

# 数据处理

## ETL 流水线

```
Extract（提取）→ Transform（转换）→ Load（加载）

原始数据（CSV/JSON/API/DB）
  → 清洗（去重、补缺、格式统一）
    → 转换（计算、聚合、关联）
      → 加载到目标（DB/文件/API）
```

## Pandas 速查

```python
import pandas as pd

# 读取
df = pd.read_csv("data.csv")
df = pd.read_json("data.json")
df = pd.read_sql("SELECT * FROM users", conn)

# 查看
df.head(10)           # 前10行
df.info()             # 列类型、空值
df.describe()         # 统计摘要（均值/方差/分位数）
df.shape              # (行数, 列数)

# 选择
df["name"]            # 单列
df[["name", "age"]]   # 多列
df[df["age"] > 18]    # 过滤
df.iloc[0:10]         # 按位置选择

# 转换
df["age"] = df["age"].astype(int)     # 类型转换
df["name"] = df["name"].str.upper()   # 字符串操作
df["score"] = df["score"].fillna(0)   # 填充空值
df.drop_duplicates()                  # 去重

# 聚合
df.groupby("department")["salary"].mean()
df["category"].value_counts()
df.pivot_table(values="sales", index="region", columns="month")

# 合并
pd.merge(users, orders, on="user_id")
pd.concat([df1, df2])

# 导出
df.to_csv("output.csv", index=False)
df.to_json("output.json")
df.to_sql("users", conn, if_exists="replace")
```

## 大文件处理（内存放不下）

```python
# 逐块读 CSV
for chunk in pd.read_csv("big.csv", chunksize=10000):
    process(chunk)

# 逐行读 JSON
import ijson
with open("big.json") as f:
    for record in ijson.items(f, "item"):
        process(record)

# 流式读文件
with open("big.txt") as f:
    for line in f:       # 一次只读一行到内存
        process(line)
```

## 常见数据问题

```
1. 空值：df.fillna() / df.dropna()
2. 重复：df.drop_duplicates()
3. 类型错误：df["col"].astype()
4. 编码问题：pd.read_csv("file", encoding="utf-8")
5. 日期解析：pd.to_datetime(df["date"])
6. 异常值：Q1-1.5*IQR < x < Q3+1.5*IQR
```
