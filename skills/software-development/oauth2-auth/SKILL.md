---
name: oauth2-auth
description: 认证授权：OAuth2流程、JWT解析、SSO单点登录、OpenID Connect.
triggers:
  - OAuth2 / 认证 / 登录
  - JWT / token
  - 单点登录 / SSO
  - 权限 / RBAC
---

# 认证与授权

## OAuth2 四种模式

```
1. 授权码模式（最安全，最常用）
   用户 → 客户端 → 授权服务器 → 返回 code → 换 token → 访问资源

2. 密码模式（已废弃）
   用户直接给客户端用户名密码 → 不安全

3. 客户端凭证模式（服务间调用）
   客户端用自己的凭证换 token，不涉及用户

4. 隐式模式（已废弃）
   直接返回 token，不安全
```

## OAuth2 流程（授权码模式）

```
1. 用户点"用GitHub登录"
2. 跳转 GitHub：github.com/login/oauth/authorize?client_id=xxx
3. 用户同意授权
4. GitHub 回调：your-app.com/callback?code=abc123
5. 后端用 code 换 access_token
6. 用 access_token 获取用户信息
```

```python
# 第5步：code 换 token
import requests
resp = requests.post("https://github.com/login/oauth/access_token", data={
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET,
    "code": request.args["code"],
})
access_token = resp.json()["access_token"]

# 第6步：获取用户信息
user = requests.get("https://api.github.com/user", headers={
    "Authorization": f"Bearer {access_token}"
}).json()
```

## JWT 结构

```
eyJhbGciOi... . eyJzdWIiOi... . SflKxwRJS...

Header.Payload.Signature

Header: {"alg": "HS256", "typ": "JWT"}
Payload: {"sub": "42", "name": "郑鑫", "iat": 1234567890}
Signature: HMACSHA256(Header.Payload, secret)

⚠️ Payload 只是 Base64 编码，不是加密！
   任何人都能解码看到内容，不要放敏感信息！
```

## 权限模型

```
RBAC（基于角色）：
  用户 → 角色 → 权限
  郑鑫 → 管理员 → 增删改查

ABAC（基于属性）：
  用户属性 + 资源属性 + 环境属性 → 是否允许
  部门=技术部 AND 时间=9-18 → 允许

简单项目：一个 roles 字段就够了
```

## 安全清单

```
□ HTTPS 全站（token 不能明文传输）
□ access_token 短期（15min），refresh_token 长期（7天）
□ refresh_token 一次性使用（用完发新的）
□ 密码 bcrypt/argon2 哈希
□ 登录失败限流（防暴力破解）
□ 敏感操作二次验证
□ JWT secret 放环境变量，不写代码里
```
