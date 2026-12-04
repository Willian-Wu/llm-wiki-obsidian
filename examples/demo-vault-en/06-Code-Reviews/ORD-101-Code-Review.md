---
tags:
  - acme-orders
  - code-review
  - orders
type: review
status: verified
ticket_id: ORD-101
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: a1b2c3d
source_paths:
  - src/modules/orders/orders.service.ts
---

# ORD-101 Code Review

## Scope

Independent review of `ORD-101` checkout idempotency implementation (`a1b2c3d`).

## Findings & Resolution

1. **High — Payload Mismatch Silent Replay**: Initial draft returned the cached order even when the caller reused an `Idempotency-Key` with different line items. **Resolved**: Added SHA-256 request payload hash comparison returning `409 Conflict` on mismatch.
2. **Low — Index Scope**: Confirmed partial unique index covers only non-null keys to preserve backward compatibility with legacy internal orders.

## Related Pages

- [[Code-Review-Index]]
- [[ORD-101-Idempotent-Order-Checkout]]
