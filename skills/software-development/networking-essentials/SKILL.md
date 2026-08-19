---
name: networking-essentials
description: 网络基础：HTTP/HTTPS、TCP/UDP、DNS、WebSocket、gRPC.
triggers:
  - HTTP / TCP / 网络
  - DNS / WebSocket
  - REST / gRPC
---

# 网络基础

## TCP vs UDP

```
TCP                     UDP
可靠（确认+重传）         不可靠（发了不管）
有序                    无序
有连接（三次握手）        无连接
慢（开销大）             快（开销小）
文件传输/网页            视频/游戏/DNS
```

## TCP 三次握手

```
Client → SYN → Server
Client ← SYN+ACK ← Server
Client → ACK → Server
连接建立，开始传数据。
```

## HTTP 状态码（面试高频）

```
1xx 信息    100 Continue
2xx 成功    200 OK / 201 Created / 204 No Content
3xx 重定向  301 永久 / 302 临时 / 304 未修改
4xx 客户端  400 错误请求 / 401 未认证 / 403 禁止 / 404 未找到
            405 方法不允许 / 429 请求过多
5xx 服务端  500 内部错误 / 502 网关错误 / 503 服务不可用
```

## HTTPS = HTTP + TLS

```
TLS 1.2 握手（简化版）：
ClientHello → ServerHello + 证书 → 密钥交换 → 加密通信

TLS 1.3：更快（1-RTT），更安全（去掉不安全算法）
```

## DNS

```
DNS = 域名 → IP 地址的电话本

查询过程：
浏览器缓存 → OS缓存 → 路由器 → ISP DNS → 根DNS → TLD → 权威DNS

记录类型：
A    域名→IPv4
AAAA 域名→IPv6
CNAME 别名
MX   邮件服务器
TXT  文本（SPF/DKIM验证）
```

## WebSocket

```
HTTP：请求-响应，客户端主动
WebSocket：全双工，双方都能主动发消息

适合：聊天、实时通知、协作编辑、游戏
```

## gRPC

```
REST：JSON over HTTP（文本，人类可读，慢）
gRPC：Protobuf over HTTP/2（二进制，机器读，快 3-10x）

适合：微服务间通信、高性能场景
不适合：浏览器直接调用（需 gRPC-web）
```

## 常见面试题

```
Q: 浏览器输入 URL 到页面显示发生了什么？
A: DNS解析 → TCP握手 → TLS握手 → HTTP请求 → 服务器处理 → 响应 → 浏览器渲染

Q: GET vs POST？
A: GET 参数在URL，幂等，可缓存。POST 参数在body，不幂等，不可缓存。

Q: Cookie vs Session vs JWT？
A: Cookie=浏览器存储，Session=服务端存储，JWT=自包含令牌
```
