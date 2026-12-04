---
tags:
  - acme-orders
  - knowledge-maintenance
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A (template page)
source_commit: N/A
---

# Ticket Page Template

> Copy this skeleton when creating a primary page for an actionable ticket. Do not create empty stubs for tickets mentioned only in passing.

```markdown
---
tags:
  - acme-orders
  - ticket
type: feature | troubleshooting
status: in-maintenance
ticket_id: ORD-XXX
updated: YYYY-MM-DD
source_checked: YYYY-MM-DD
source_commit: short-git-hash
source_paths:
  - src/path/to/file.ts
---

# ORD-XXX Ticket Title

## One-Line Summary

One verified sentence stating the feature outcome or bug resolution.

## Problem & Final Solution

- **Problem:** One plain sentence describing the issue or requirement gap.
- **Final Solution:** One plain sentence describing the landed solution (write "Not yet determined" if unresolved).

## Key Changes

- Visible behavior, API, schema, or internal changes.

## Verification & Status

Exact commands/tests executed and any remaining unverified scope.

## Context & Decisions

Trade-offs and rationale.

## Code Paths

- `src/path/to/file.ts` (`symbol`): change summary.

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Ticket-Index]]
```

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Ticket-Index]]
