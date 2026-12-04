---
tags:
  - acme-orders
  - architecture
type: architecture
status: verified
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: a1b2c3d
source_paths:
  - src/main.ts
  - src/app.module.ts
  - package.json
---

# Architecture and Modules

## Summary

`acme-orders-api` is a modular TypeScript HTTP service backed by PostgreSQL and Redis. All external payment webhooks are persisted into an append-only inbox table before mutating order state.

## Module Boundaries

- `src/modules/orders`: Checkout creation, idempotency key persistence, and state transitions (see [[Order-Lifecycle-and-Webhooks]]).
- `src/modules/payments`: Payment gateway webhook signature validation and reconciliation worker.
- `src/modules/auth`: JWT verification guard and route allowlist (see [[REST-API-Guide]]).
- `src/shared/locks`: PostgreSQL advisory lock helpers preventing concurrent state races.

## Hard Constraints

- Database schema changes must be delivered via explicit files under `src/migrations/`; runtime auto-sync is disabled.
- Secrets are injected via environment variables (`DATABASE_URL`, `JWT_PUBLIC_KEY`, `PAYMENT_WEBHOOK_SECRET`); never commit or document real values.

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[REST-API-Guide]]
- [[Order-Lifecycle-and-Webhooks]]
- [[Source-Map]]
