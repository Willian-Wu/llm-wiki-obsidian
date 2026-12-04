---
tags:
  - acme-orders
  - orders
  - webhooks
type: architecture
status: in-maintenance
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: a1b2c3d
source_paths:
  - src/modules/orders/orders.service.ts
  - src/modules/payments/webhook-processor.service.ts
---

# Order Lifecycle and Webhooks

## State Machine

`PENDING` -> `PAID` -> `FULFILLED` (or `PAID` -> `REFUNDED`). Terminal states (`FULFILLED`, `REFUNDED`, `CANCELED`) reject backward transitions.

## Concurrency & Idempotency Guarantees

- Checkout requests are deduplicated per `(account_id, idempotency_key)` with a 24-hour TTL (see [[ORD-101-Idempotent-Order-Checkout]]).
- Payment webhooks acquire a per-order lock before updating `orders.status` to prevent duplicate refund races (see [[ORD-102-Duplicate-Webhook-Refund-Race]]).

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[ORD-101-Idempotent-Order-Checkout]]
- [[ORD-102-Duplicate-Webhook-Refund-Race]]
- [[Source-Map]]
