---
tags:
  - acme-orders
  - ticket
  - orders
type: feature
status: pending-verification
status_detail: Unit and integration tests passed locally; awaiting staging deploy verification.
ticket_id: ORD-101
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: a1b2c3d
source_paths:
  - src/modules/orders/orders.controller.ts
  - src/modules/orders/orders.service.ts
  - src/migrations/1731888000000-AddOrderIdempotencyKey.ts
---

# ORD-101 Idempotent Order Checkout

## One-Line Summary

Enforce `Idempotency-Key` deduplication on `POST /v1/orders/checkout` so mobile retry storms return the original order instead of creating duplicates.

## Problem & Final Solution

- **Problem:** Retried checkout requests after mobile network timeouts created duplicate pending orders for the same cart.
- **Final Solution:** Persist a unique `(account_id, idempotency_key)` constraint on `orders` and replay the original order response when a matching key arrives with an identical payload hash.

## Key Changes

- Required `Idempotency-Key` header on `POST /v1/orders/checkout` (returns `400` if missing, `409` if reused with a different cart payload).
- Added migration `1731888000000-AddOrderIdempotencyKey.ts` with a partial unique index.

## Verification & Status

- Ran `npm test -- orders.service.spec.ts` (12 passed) and `npx eslint src/modules/orders/`.
- Staging deployment smoke test is still pending (tracked in [[Pending-Verification]]).

## Context & Decisions

Chose a PostgreSQL unique constraint over Redis-only locking so idempotency survives cache evictions and restarts.

## Code Paths

- `src/modules/orders/orders.controller.ts` (`createCheckout`): extracts and validates `Idempotency-Key`.
- `src/modules/orders/orders.service.ts` (`checkoutIdempotent`): handles insert-or-replay transaction.

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Ticket-Index]]
- [[Order-Lifecycle-and-Webhooks]]
- [[ORD-101-Code-Review]]
