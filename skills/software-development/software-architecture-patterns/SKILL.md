---
name: software-architecture-patterns
description: 软件架构模式：分层、六边形、CQRS、事件驱动、微内核.
triggers:
  - 架构设计 / 软件架构
  - 分层架构 / 六边形架构
  - CQRS / 事件驱动
  - 技术选型
---

# 软件架构模式速查

借鉴 mehdihadeli/awesome-software-architecture (12k⭐)。

## 一、分层架构（最常用）

```
表现层 (Web/API)
  ↓
业务层 (Service)
  ↓
数据层 (Repository/DAO)
  ↓
数据库
```

每层只依赖下一层。简单、好理解、适合大多数项目。

## 二、六边形架构（端口与适配器）

```
         ┌──────────────┐
  Web →  │   核心业务逻辑  │ ← DB
  CLI →  │  (纯Python)   │ ← API
  Test → │  (无框架依赖)  │ ← MQ
         └──────────────┘
```

核心业务逻辑不依赖任何外部框架。通过"端口"（接口）和"适配器"（实现）与外部交互。

```python
# 端口（抽象）
class UserRepository(ABC):
    @abstractmethod
    def find_by_id(self, id): pass

# 适配器（具体实现）
class PostgresUserRepo(UserRepository):
    def find_by_id(self, id):
        return db.query(...)
```

好处：换数据库/换框架不影响核心逻辑。

## 三、CQRS（读写分离）

```
写操作 → Command → 写模型 → 写库
读操作 → Query   → 读模型 → 读库（可缓存/优化）
```

读写用不同的模型和数据库。适合读写量差异大的系统。

## 四、事件驱动

```
服务A → 发布"订单已支付"事件
服务B → 订阅 → 发邮件
服务C → 订阅 → 更新库存
```

服务之间不直接调用，通过事件解耦。适合微服务、异步处理。

```python
# 简单事件总线
from collections import defaultdict

class EventBus:
    def __init__(self):
        self._handlers = defaultdict(list)

    def on(self, event_type, handler):
        self._handlers[event_type].append(handler)

    def emit(self, event_type, data):
        for handler in self._handlers[event_type]:
            handler(data)

bus = EventBus()
bus.on("order_paid", send_email)
bus.emit("order_paid", {"order_id": 42})
```

## 五、微内核（插件架构）

```
核心（最小功能集）
  ├── 插件A（可选功能）
  ├── 插件B
  └── 插件C
```

核心很小，功能通过插件扩展。适合 IDE、构建工具、Hermes（本身就是微内核+技能插件）。

## 六、管道-过滤器

```
输入 → 过滤器A → 过滤器B → 过滤器C → 输出
```

每个过滤器独立，可以组合、替换、并行。适合数据处理、编译器、ETL。

## 选型决策

| 场景 | 推荐架构 |
|------|---------|
| 简单 CRUD 应用 | 分层架构 |
| 需要换数据库/框架 | 六边形架构 |
| 读写差异大 | CQRS |
| 微服务/异步 | 事件驱动 |
| 插件系统 | 微内核 |
| 数据处理流水线 | 管道-过滤器 |

## 架构原则（SOLID + 补充）

```
S 单一职责：一个模块只做一件事
O 开闭原则：加功能不改旧代码
L 里氏替换：子类能替换父类
I 接口隔离：接口小而专
D 依赖倒置：依赖抽象不依赖具体

补充：
松耦合：改一个模块不影响其他
高内聚：相关功能放一起
DRY：不要重复代码
YAGNI：不要过度设计（You Ain't Gonna Need It）
KISS：保持简单
```
