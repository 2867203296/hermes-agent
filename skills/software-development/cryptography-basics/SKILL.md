---
name: cryptography-basics
description: 密码学基础：对称加密、非对称加密、哈希、数字签名、TLS.
triggers:
  - 加密 / 密码学
  - AES / RSA / SHA
  - TLS / HTTPS
  - 数字签名 / 证书
---

# 密码学基础

## 三大基石

```
1. 哈希（Hash）
   任意长度 → 固定长度
   单向（不可逆），碰撞抵抗
   SHA-256, SHA-3, BLAKE3
   用途：密码存储(bcrypt)、文件校验、数字签名

2. 对称加密
   同一把钥匙加密和解密
   快，但钥匙怎么安全传递？
   AES-256-GCM, ChaCha20-Poly1305
   用途：大数据加密、TLS数据传输

3. 非对称加密
   公钥加密，私钥解密
   慢，但钥匙传递安全
   RSA-2048, ECDSA, Ed25519
   用途：数字签名、密钥交换
```

## TLS 握手（简化版）

```
客户端                              服务端
ClientHello ─────────────────────→
  (支持的算法、随机数)
          ←───────────────────── ServerHello + 证书
                                    (选定算法、随机数、公钥)

验证证书 → 生成密钥 → 加密通信
```

## 密码存储

```python
# ✗ 永远不这样做
password = "123456"
hash = md5(password)  # MD5 已破解，彩虹表秒查

# ✓ bcrypt（自动加盐+慢哈希防暴力破解）
import bcrypt
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))
# rounds 越大越慢 → 攻击者暴力破解越贵

if bcrypt.checkpw(input_password.encode(), hashed):
    print("密码正确")
```

## JWT 签名

```
JWT = Header.Payload.Signature

验签过程：
1. 收到 JWT
2. 用服务器密钥重新计算 Signature
3. 对比是否匹配 → 匹配说明没有被篡改

关键：Signature 保证完整性（不是保密性！）
Payload 只是 Base64，任何人能解码看到内容。
```

## 实用原则

```
✗ 自己发明加密算法
✗ 用 MD5/SHA1 做密码哈希
✗ 用 ECB 模式
✗ 用固定 IV/盐值

✓ 用标准库（cryptography/pycryptodome）
✓ 密码用 bcrypt/argon2
✓ AES 用 GCM 模式（加密+认证）
✓ 随机 IV/盐值每次都不一样
```
