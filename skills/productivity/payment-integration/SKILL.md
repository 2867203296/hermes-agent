---
name: payment-integration
description: 支付集成：Stripe/支付宝/微信支付、Webhook、退款、对账.
triggers:
  - 支付 / 收款 / Stripe
  - 支付宝 / 微信支付
  - 订阅 / 退款
---

# 支付集成

## 支付方式对比

```
国内：支付宝、微信支付（扫码/H5/APP）
国外：Stripe、PayPal（信用卡/Apple Pay/Google Pay）

卖数字产品：面包多、小报童（平台帮你搞定支付）
自己做 SaaS：Stripe（国外）+ 支付宝（国内）
```

## Stripe（推荐，API 最优雅）

```python
import stripe
stripe.api_key = "sk_live_xxx"

# 创建支付会话
session = stripe.checkout.Session.create(
    payment_method_types=['card', 'alipay'],
    line_items=[{
        'price_data': {
            'currency': 'cny',
            'product_data': {'name': 'AI Agent 入门指南'},
            'unit_amount': 2900,  # 29元 = 2900分
        },
        'quantity': 1,
    }],
    mode='payment',
    success_url='https://yoursite.com/success',
    cancel_url='https://yoursite.com/cancel',
)
# 返回 session.url → 用户跳转支付

# Webhook：支付成功后 Stripe 回调你的服务器
@app.post("/stripe-webhook")
async def stripe_webhook(request):
    payload = await request.body()
    event = stripe.Webhook.construct_event(
        payload, request.headers['stripe-signature'], webhook_secret
    )
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        fulfill_order(session)  # 发货
    return {"status": "ok"}
```

## 支付宝

```python
# 当面付（扫码支付）
from alipay import AliPay

alipay = AliPay(
    appid="你的APPID",
    app_private_key_path="private_key.pem",
    alipay_public_key_path="alipay_public_key.pem",
    sign_type="RSA2",
)

# 生成支付链接
order_string = alipay.api_alipay_trade_page_pay(
    out_trade_no="ORDER20260730001",
    total_amount=29.00,
    subject="AI Agent 入门指南",
    return_url="https://yoursite.com/success",
)
pay_url = f"https://openapi.alipay.com/gateway.do?{order_string}"
```

## 订阅模式

```python
# Stripe 订阅
product = stripe.Product.create(name="AI Agent Pro")
price = stripe.Price.create(
    product=product.id,
    unit_amount=7900,  # ¥79/月
    currency='cny',
    recurring={'interval': 'month'},
)

# 创建订阅
subscription = stripe.Subscription.create(
    customer=customer_id,
    items=[{'price': price.id}],
)
```

## 退款

```python
# Stripe 退款
stripe.Refund.create(payment_intent=payment_intent_id)

# 支付宝退款
alipay.api_alipay_trade_refund(
    out_trade_no="ORDER20260730001",
    refund_amount=29.00,
)
```

## 安全

```
1. 验证 Webhook 签名（防伪造回调）
2. 幂等处理（同一笔支付多次回调）
3. 不信任客户端（金额必须在服务端验证）
4. 密钥放环境变量
5. 记录所有支付日志
```
