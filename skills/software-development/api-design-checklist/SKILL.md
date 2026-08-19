---
name: api-design-checklist
description: API设计规范：RESTful、认证、限流、分页、错误格式、安全.
triggers:
  - API 设计 / REST
  - 接口规范
  - API 安全
  - 限流 / 分页
---

# API 设计规范

借鉴 Microsoft API Guidelines (23k⭐) + API Security Checklist (23k⭐)。

## RESTful 原则

### URL 设计
```
✓ GET    /api/v1/users          # 获取列表
✓ GET    /api/v1/users/42       # 获取单个
✓ POST   /api/v1/users          # 创建
✓ PUT    /api/v1/users/42       # 全量更新
✓ PATCH  /api/v1/users/42       # 部分更新
✓ DELETE /api/v1/users/42       # 删除

✗ GET    /api/getUsers          # 动词
✗ POST   /api/createUser        # 动词
✗ GET    /api/v1/user           # 单复数不一致
```

### 查询参数
```
GET /api/v1/users?page=2&limit=20&sort=-created_at&q=search_term
```

## 响应格式

### 成功
```json
{
  "data": { "id": 42, "name": "郑鑫" },
  "meta": { "request_id": "abc-123" }
}
```

### 列表 + 分页
```json
{
  "data": [...],
  "pagination": {
    "page": 2,
    "limit": 20,
    "total": 156,
    "total_pages": 8
  }
}
```

### 错误
```json
{
  "error": {
    "code": "INVALID_PARAMETER",
    "message": "age 必须是正整数",
    "details": [{"field": "age", "reason": "不能为负数"}]
  }
}
```

## HTTP 状态码

| 码 | 含义 | 何时用 |
|----|------|--------|
| 200 | OK | GET/PUT 成功 |
| 201 | Created | POST 创建成功 |
| 204 | No Content | DELETE 成功 |
| 400 | Bad Request | 参数错误 |
| 401 | Unauthorized | 未认证 |
| 403 | Forbidden | 无权限 |
| 404 | Not Found | 资源不存在 |
| 409 | Conflict | 资源冲突（唯一键重复）|
| 422 | Unprocessable | 参数合法但业务不通过 |
| 429 | Too Many | 限流 |
| 500 | Server Error | 服务端错误 |

## 认证

```http
Authorization: Bearer <jwt_token>
```

JWT 原则：
- 过期时间不要太长（access 15min, refresh 7天）
- 不存敏感信息在 payload 里
- 用 HTTPS 传输

## 限流（Rate Limiting）

响应头：
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1620000000
```

超过限制返回 429。

## 版本管理

三种方式：
```
/api/v1/users          # URL 版本（最常用）
Accept: application/vnd.api.v1+json  # Header 版本
?version=1             # 参数版本
```

## 安全清单

□ 全部用 HTTPS（TLS 1.2+）
□ 不用 Basic Auth
□ 输入验证（类型、长度、范围）
□ SQL 注入防护（参数化查询）
□ 输出编码（防 XSS）
□ CORS 白名单
□ 请求体大小限制
□ 超时设置
□ 敏感数据不输出到日志
□ API Key 放 Header 不放 URL
