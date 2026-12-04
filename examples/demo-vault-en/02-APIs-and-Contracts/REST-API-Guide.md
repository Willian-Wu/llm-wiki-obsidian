---
tags:
  - acme-orders
  - api
type: reference
status: verified
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: a1b2c3d
source_paths:
  - src/modules/orders/orders.controller.ts
  - src/modules/payments/webhooks.controller.ts
  - src/guards/auth.guard.ts
---

# REST API Guide

## Authentication & Request Pipeline

- All routes require a valid Bearer JWT verified by `AuthGuard`, except explicit `@PublicRoute()` endpoints (`/health`, `/webhooks/payments`).
- Global validation strips unknown DTO properties (`whitelist: true`).

## Core Endpoints

| Method | Path | Auth | Notes |
| --- | --- | --- | --- |
| `POST` | `/v1/orders/checkout` | JWT | Requires `Idempotency-Key` header; see [[ORD-101-Idempotent-Order-Checkout]] |
| `GET` | `/v1/orders/:id` | JWT | Scoped to authenticated account owner |
| `POST` | `/webhooks/payments` | HMAC signature | Verified via `PAYMENT_WEBHOOK_SECRET`; see [[Order-Lifecycle-and-Webhooks]] |

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Architecture-and-Modules]]
- [[Order-Lifecycle-and-Webhooks]]
