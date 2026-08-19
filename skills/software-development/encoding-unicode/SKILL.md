---
name: encoding-unicode
description: 编码与Unicode：UTF-8、Base64、JSON/Protobuf、乱码解决.
triggers:
  - 编码 / 乱码 / UTF-8
  - Base64 / Protobuf
  - JSON / 序列化
---

# 编码与序列化

## Unicode 与 UTF-8

```
Unicode：给每个字符分配唯一编号（码点）
  A → U+0041
  中 → U+4E2D
  😀 → U+1F600

UTF-8：把码点变成字节的编码方式
  A → 0x41（1字节）
  中 → 0xE4 0xB8 0xAD（3字节）
  😀 → 0xF0 0x9F 0x98 0x80（4字节）

UTF-8 兼容 ASCII，变长编码，全世界通用。
```

## 乱码解决

```python
# Python 3 字符串是 Unicode
s = "你好"

# 编码：字符串 → 字节
b = s.encode("utf-8")  # b'\xe4\xbd\xa0\xe5\xa5\xbd'

# 解码：字节 → 字符串
s2 = b.decode("utf-8")  # "你好"

# 常见乱码原因：
# 1. 用错编码解码（UTF-8写的用GBK读）
# 2. BOM头（Windows记事本UTF-8带BOM）
# 3. Latin-1/ISO-8859-1 只能处理西欧字符
```

## Base64

```
作用：把二进制数据转成纯文本（ASCII字符）。

为什么需要？
- JSON/XML 不能直接放二进制
- 邮件协议只支持文本
- URL 不能有特殊字符

Base64 编码后体积增加约 33%。

data:image/png;base64,iVBORw0KGgo...  ← Data URL
```

## 序列化格式对比

```
JSON:   可读，慢，体积大。适合Web API。
        没有日期类型，没有二进制。

Protobuf: 二进制，快3-10x，体积小。适合微服务。
          需要定义.proto文件，不可读。

MessagePack: JSON的二进制版。比JSON小但保留JSON结构。
             适合不需要proto文件的场景。

YAML:   可读，支持注释，复杂。适合配置文件。

pickle: Python专用，不安全（不要反序列化不信任的数据）
```

```python
# JSON
import json
data = json.dumps({"name": "郑鑫", "age": 25})
json.loads(data)

# MessagePack
import msgpack
data = msgpack.packb({"name": "郑鑫", "age": 25})
msgpack.unpackb(data)
```

## 日期时间格式

```python
# ISO 8601：国际标准日期格式
"2026-07-30T14:30:00+08:00"

# Unix 时间戳：1970-01-01 以来的秒数
import time
time.time()  # 1620000000.123

# 永远用 UTC 存储，显示时转用户时区
# 永远用 ISO 8601 格式传输日期
# 永远不用两位年份（"26" → 哪一年？）
```
