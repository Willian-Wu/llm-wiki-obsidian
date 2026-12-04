---
tags:
  - acme-orders
  - ticket-index
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A (index page)
source_commit: N/A
---

# Ticket Index

> One primary page per actionable ticket. Keep the one-line summary and status aligned with each ticket page.

| Ticket | Page | Type | Status | One-Line Summary |
| --- | --- | --- | --- | --- |
| ORD-101 | [[ORD-101-Idempotent-Order-Checkout]] | feature | pending-verification | Enforce `Idempotency-Key` deduplication on checkout to prevent duplicate orders on client retries. |
| ORD-102 | [[ORD-102-Duplicate-Webhook-Refund-Race]] | troubleshooting | verified | Serialize payment webhook updates per order with a row lock to stop duplicate refund webhooks from double-crediting. |

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Pending-Verification]]
- [[Ticket-Page-Template]]
