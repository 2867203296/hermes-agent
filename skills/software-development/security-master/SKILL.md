---
name: security-master
description: 安全大师：OWASP Top10、SQL注入、XSS、CSRF、加密、密钥管理.
triggers:
  - 安全 / security
  - SQL注入 / XSS / CSRF
  - OWASP / 漏洞
  - 加密 / 密钥
  - 安全编码
---

# Security Master

合并 OWASP Top10 + SQL注入/XSS/CSRF防护 + OAuth2/JWT认证授权 + 密码学(AES/RSA/TLS)。

## OWASP Top 10 速查

| 风险 | 说明 | 防护 |
|------|------|------|
| 1. 访问控制失效 | 普通用户访问管理功能 | 服务端权限校验 |
| 2. 加密失效 | 明文传密码、弱加密 | HTTPS + bcrypt |
| 3. 注入 | SQL/命令/XXE注入 | 参数化查询 |
| 4. 不安全设计 | 无速率限制、无输入验证 | 架构阶段就考虑 |
| 5. 安全配置错误 | 默认密码、调试模式开启 | 配置审计 |
| 6. 脆弱组件 | 用有漏洞的旧版本 | 定期更新依赖 |
| 7. 认证失效 | 弱密码、会话固定 | MFA、安全cookie |
| 8. 软件和数据完整性 | 反序列化、CI/CD攻击 | 签名验证 |
| 9. 日志监控缺失 | 被入侵了不知道 | 集中日志+告警 |
| 10. SSRF | 服务端请求伪造 | URL白名单 |

## SQL 注入防护

```python
# ✗ 危险
cursor.execute(f"SELECT * FROM users WHERE name='{name}'")
# 输入 ' OR '1'='1' -- → 返回所有用户

# ✓ 参数化查询
cursor.execute("SELECT * FROM users WHERE name=?", (name,))

# ✓ ORM（自动参数化）
User.query.filter_by(name=name).first()
```

## XSS 防护

```python
# ✗ 直接渲染用户输入
return f"<h1>Hello, {user_input}</h1>"
# 输入 <script>alert('xss')</script> → 脚本执行

# ✓ 转义输出
from markupsafe import escape
return f"<h1>Hello, {escape(user_input)}</h1>"
```

## 密码存储

```python
# ✗ MD5/SHA1（已被破解，彩虹表秒查）
# ✗ 明文存密码

# ✓ bcrypt/argon2
import bcrypt
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
bcrypt.checkpw(password.encode(), hashed)  # 验证
```

## JWT 安全

```
✓ 设过期时间（access 15min, refresh 7天）
✓ HTTPS 传输
✓ 不存敏感信息在 payload
✗ 不要把 JWT secret 写死在代码里
✗ 不要接受"none"算法
```

## CSRF 防护

```python
# 关键操作需要 CSRF token
# FastAPI 示例：
from fastapi_csrf import CSRFProtect
@router.post("/transfer", dependencies=[Depends(csrf_protect)])
```

## 密钥管理

```
✗ 密钥写死在代码里
✗ 密钥提交到 git
✓ 环境变量（.env 不提交）
✓ GitHub Secrets（CI/CD）
✓ 密钥管理服务（生产环境）
```

## 安全检查清单

```
□ HTTPS 全站（TLS 1.2+）
□ 参数化查询（防注入）
□ 输入验证 + 输出转义
□ 密码 bcrypt/argon2 哈希
□ JWT 有过期时间
□ CORS 白名单
□ 请求速率限制
□ 依赖定期更新
□ 敏感操作记录审计日志
□ 错误信息不泄露内部细节
```
