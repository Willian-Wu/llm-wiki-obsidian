---
tags:
  - acme-orders
  - api
type: 参考
status: 已验证
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: a1b2c3d
source_paths:
  - src/modules/orders/orders.controller.ts
  - src/modules/payments/webhooks.controller.ts
  - src/guards/auth.guard.ts
---

# REST API 导航

## 认证与请求管线

- 除显式标记 `@PublicRoute()` 的路由（`/health`、`/webhooks/payments`）外，全部接口均经过 `AuthGuard` 校验 Bearer JWT。
- 全局校验管线开启 `whitelist: true`，会自动剥离 DTO 未声明的字段。

## 核心接口

| 方法 | 路径 | 认证方式 | 说明 |
| --- | --- | --- | --- |
| `POST` | `/v1/orders/checkout` | JWT | 必填 `Idempotency-Key` 请求头；见 [[ORD-101 订单下单接口幂等性改造]] |
| `GET` | `/v1/orders/:id` | JWT | 仅允许当前登录账号查询自有订单 |
| `POST` | `/webhooks/payments` | HMAC 签名 | 使用 `PAYMENT_WEBHOOK_SECRET` 验签；见 [[订单状态机与支付回调]] |

## 相关页面

- [[00-项目知识库]]
- [[系统架构与模块边界]]
- [[订单状态机与支付回调]]
