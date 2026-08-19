---
name: message-queue-patterns
description: 消息队列：发布订阅、死信队列、幂等消费、Kafka/Redis.
triggers:
  - 消息队列 / MQ / Kafka
  - 发布订阅 / 异步
  - 死信队列 / 重试
---

# 消息队列

## 为什么需要消息队列

```
没有MQ：A直接调B → B挂了A也挂
有MQ：  A → MQ → B → A不用等B

削峰：突发流量进队列，消费者慢慢处理
解耦：A和B不直接依赖
异步：发邮件/生成报表等耗时操作异步处理
```

## 三种模式

```
1. 点对点（Queue）
   生产者 → Queue → 消费者
   一条消息只被一个消费者处理

2. 发布订阅（Pub/Sub）
   生产者 → Topic → 消费者A
                  → 消费者B
                  → 消费者C
   一条消息所有订阅者都收到

3. 请求-回复
   客户端 → Request Queue → 服务端
   客户端 ← Reply Queue ← 服务端
```

## Redis 实现

```python
# 简单队列
redis.lpush("tasks", json.dumps(task))      # 生产
task = redis.brpop("tasks", timeout=5)       # 消费（阻塞等）

# 发布订阅
redis.publish("channel:order", "订单已支付")  # 发布

pubsub = redis.pubsub()
pubsub.subscribe("channel:order")
for msg in pubsub.listen():                  # 订阅
    process(msg["data"])

# 延迟队列（Sorted Set）
# score = 执行时间戳
redis.zadd("delayed", {task_json: future_timestamp})
# 定时任务：取 score <= now 的任务执行
```

## 关键概念

```
死信队列（DLQ）：处理失败的消息放这里，人工处理
消息重试：失败后重试 N 次，指数退避（1s, 2s, 4s, 8s...）
幂等消费：同一条消息处理多次结果一样（防重复）
消息顺序：需要顺序的场景用单分区
```

## 选型

```
轻量/小项目：Redis（你已经在用）
高吞吐/大数据：Kafka（日志、流处理）
可靠/复杂路由：RabbitMQ（金融、订单）
云原生：AWS SQS / Google Pub/Sub
```

## 常见问题

```
消息丢失：持久化 + 手动确认（ack）
消息重复：消费端幂等处理
消息积压：加消费者 + 扩容队列
消息顺序：单分区保证有序
```
