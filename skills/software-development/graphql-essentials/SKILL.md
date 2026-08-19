---
name: graphql-essentials
description: GraphQL：Schema、Query/Mutation、Resolver、vs REST.
triggers:
  - GraphQL / schema
  - Query / Mutation
  - REST vs GraphQL
---

# GraphQL

## vs REST

```
REST：服务端定义端点，客户端调
  GET  /api/users       → 所有用户
  GET  /api/users/42    → 单个用户
  GET  /api/users/42/posts → 用户的文章

GraphQL：客户端定义要什么，服务端给什么
  一个端点 POST /graphql

  客户端说："我要名字+邮箱+最近3篇文章的标题"
  服务端就只返回这些，不多不少。
```

## Schema 定义

```graphql
type User {
  id: ID!
  name: String!
  email: String
  age: Int
  posts(limit: Int = 10): [Post!]!
}

type Post {
  id: ID!
  title: String!
  content: String!
  author: User!
  createdAt: String!
}

type Query {
  user(id: ID!): User
  users(page: Int): [User!]!
  searchPosts(q: String!): [Post!]!
}

type Mutation {
  createUser(name: String!, email: String!): User!
  updateUser(id: ID!, name: String): User!
  deleteUser(id: ID!): Boolean!
}
```

## 查询

```graphql
# 客户端只取需要的字段
query {
  user(id: "42") {
    name
    email
    posts(limit: 3) {
      title
      createdAt
    }
  }
}

# 返回（刚好是请求的字段，不多不少）
{
  "data": {
    "user": {
      "name": "郑鑫",
      "email": "xxx@xx.com",
      "posts": [
        {"title": "AI Agent 入门", "createdAt": "2026-07-30"}
      ]
    }
  }
}
```

## Python 实现

```python
# Strawberry（推荐，类型安全）
import strawberry

@strawberry.type
class User:
    id: strawberry.ID
    name: str
    email: str | None

@strawberry.type
class Query:
    @strawberry.field
    def user(self, id: strawberry.ID) -> User | None:
        return db.get_user(id)

schema = strawberry.Schema(query=Query)
```

## N+1 问题

```graphql
# 查10个用户 → 每个用户的posts再查一次 = 11次查询
query {
  users { name, posts { title } }
}

# 解决：DataLoader 批量查询
# 把 N 个 posts 查询合并成 1 个 IN 查询
```

## 选型

```
REST：简单、缓存友好、工具链成熟 → 大多数场景
GraphQL：复杂关联查询、多客户端（Web/iOS/Android）→ 前端驱动
gRPC：微服务间高性能通信
```
