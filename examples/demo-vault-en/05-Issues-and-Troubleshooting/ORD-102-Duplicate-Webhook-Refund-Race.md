---
tags:
  - acme-orders
  - ticket
  - webhooks
type: troubleshooting
status: verified
ticket_id: ORD-102
updated: 2026-11-17
source_checked: 2026-11-17
source_commit: 9f8e7d6
source_paths:
  - src/modules/payments/webhook-processor.service.ts
  - src/shared/locks/order-lock.util.ts
---

# ORD-102 Duplicate Webhook Refund Race

## Summary

Two concurrent `payment.refunded` webhooks for the same order bypassed an unlocked status check and emitted two refund credit events. Fixed by acquiring a per-order transaction lock and checking unique `webhook_event_id` before state mutation.

## Problem & Final Solution

- **Problem:** Concurrent duplicate refund webhooks from the payment provider occasionally credited the same order twice.
- **Final Solution:** Persist `webhook_event_id` with a unique index and wrap order state transitions in `SELECT ... FOR UPDATE` inside a single database transaction.

## Symptoms & Blast Radius

- Observed on 0.2% of refunded orders when the payment gateway retried a slow webhook within 200ms.
- Led to duplicate wallet credit ledger rows for the same `order_id`.

## Root Cause

`WebhookProcessorService.handleRefund()` read `order.status` outside a transaction, allowing two workers to see `status === 'PAID'` simultaneously before either wrote `'REFUNDED'`.

## Code Paths

- `src/modules/payments/webhook-processor.service.ts` (`handleRefund`): now opens a transaction and locks the order row.
- `src/shared/locks/order-lock.util.ts` (`withOrderRowLock`): shared locking helper.

## Fix

1. Added a unique constraint on `webhook_inbox(provider_event_id)` for exact retry deduplication.
2. Wrapped `handleRefund()` in `withOrderRowLock(orderId)` so distinct refund events for the same order serialize cleanly.

## Verification

- Added concurrency regression test (`webhook-processor.spec.ts`) firing 5 parallel refund deliveries; verified exactly 1 state transition and 1 credit entry.
- Verified in staging with replayed webhook bursts.

## Reusable Diagnostics

Query duplicate ledger credits by order:

```sql
SELECT order_id, COUNT(*)
FROM wallet_credits
WHERE reason = 'ORDER_REFUND'
GROUP BY order_id
HAVING COUNT(*) > 1;
```

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Ticket-Index]]
- [[Order-Lifecycle-and-Webhooks]]
