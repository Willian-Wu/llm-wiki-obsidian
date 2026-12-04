---
tags:
  - acme-orders
  - knowledge-maintenance
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: a1b2c3d
---

# Source Map

## Page-to-Code Mapping

| Knowledge Page | Primary Code Sources | Staleness Signals |
| --- | --- | --- |
| [[Architecture-and-Modules]] | `src/main.ts`, `src/app.module.ts`, `package.json` | New top-level modules, global providers, or bootstrap changes |
| [[REST-API-Guide]] | `src/modules/orders/orders.controller.ts`, `src/modules/payments/webhooks.controller.ts`, `src/guards/auth.guard.ts` | Route additions/removals, allowlist or validation pipe changes |
| [[Order-Lifecycle-and-Webhooks]] | `src/modules/orders/orders.service.ts`, `src/modules/payments/webhook-processor.service.ts` | State transition rules, idempotency TTL, or locking strategy changes |
| [[ORD-101-Idempotent-Order-Checkout]] | `src/modules/orders/orders.controller.ts`, `src/modules/orders/orders.service.ts`, `src/migrations/1731888000000-AddOrderIdempotencyKey.ts` | `Idempotency-Key` validation, payload hash mismatch status, or unique index changes |
| [[ORD-102-Duplicate-Webhook-Refund-Race]] | `src/modules/payments/webhook-processor.service.ts`, `src/shared/locks/order-lock.util.ts` | Refund transaction locking or `webhook_inbox` deduplication changes |
| [[ORD-101-Code-Review]] | `src/modules/orders/orders.service.ts` | Follow-up changes to checkout idempotency logic |

## Cross-Cutting Impact Matrix

| Code Area Changed | Must Re-Check Pages |
| --- | --- |
| `src/app.module.ts`, `src/main.ts` | [[Architecture-and-Modules]], [[REST-API-Guide]] |
| `src/guards/auth.guard.ts` | [[Architecture-and-Modules]], [[REST-API-Guide]] |
| `src/modules/payments/**` | [[Order-Lifecycle-and-Webhooks]], [[ORD-102-Duplicate-Webhook-Refund-Race]] |
| `src/migrations/**` | [[Architecture-and-Modules]], relevant ticket page |

## Verification Priority

1. Current working tree source code and tests.
2. Migrations, configuration, and deployment files.
3. Knowledge base pages.
4. README, old PR descriptions, and verbal discussions.

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[KB-Health-Check]]
- [[KB-Maintenance-Log]]
