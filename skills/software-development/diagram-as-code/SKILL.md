---
name: diagram-as-code
description: 代码画图：Mermaid流程图/序列图/甘特图、PlantUML架构图.
triggers:
  - 画图 / 流程图 / 架构图
  - Mermaid / PlantUML
  - 序列图 / 甘特图
---

# 代码画图（Diagram as Code）

## Mermaid（Markdown 内嵌）

### 流程图
```mermaid
graph TD
    A[用户请求] --> B{认证?}
    B -->|是| C[处理请求]
    B -->|否| D[返回401]
    C --> E{有缓存?}
    E -->|是| F[返回缓存]
    E -->|否| G[查数据库]
    G --> H[写缓存]
    H --> F
```

### 序列图
```mermaid
sequenceDiagram
    Client->>API: GET /users
    API->>DB: SELECT * FROM users
    DB-->>API: results
    API->>Cache: SET users
    API-->>Client: JSON response
```

### 甘特图
```mermaid
gantt
    title 项目计划
    dateFormat  YYYY-MM-DD
    section 开发
    需求分析    :done, 2026-07-01, 3d
    编码        :active, 2026-07-04, 5d
    测试        :2026-07-09, 3d
    section 部署
    staging     :2026-07-12, 1d
    上线        :2026-07-13, 1d
```

### 状态图
```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Paid: 支付
    Pending --> Cancelled: 取消
    Paid --> Shipped: 发货
    Shipped --> Delivered: 签收
    Delivered --> [*]
```

## PlantUML（架构图）

```plantuml
@startuml
package "前端" {
    [Web App]
    [Mobile App]
}
package "API Gateway" {
    [Nginx]
}
package "服务层" {
    [User Service]
    [Order Service]
}
database "数据库" {
    [PostgreSQL]
    [Redis]
}
[Web App] --> [Nginx]
[Mobile App] --> [Nginx]
[Nginx] --> [User Service]
[Nginx] --> [Order Service]
[User Service] --> [PostgreSQL]
[Order Service] --> [PostgreSQL]
[Order Service] --> [Redis]
@enduml
```

## 在哪用

```
GitHub README → Mermaid（原生支持！）
Obsidian     → Mermaid（原生支持！）
技术文档     → Mermaid + PlantUML
PPT          → 截图粘贴
```

## vs 画图工具

```
Draw.io/Visio：拖拽，灵活但慢
Mermaid：代码，快，版本可控（git diff 能看到改了什么）
```
