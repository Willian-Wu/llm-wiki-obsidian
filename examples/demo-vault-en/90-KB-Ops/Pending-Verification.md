---
tags:
  - acme-orders
  - knowledge-maintenance
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A (ops page)
source_commit: N/A
---

# Pending Verification

> Standard `status` enum: `draft`, `in-maintenance`, `implemented`, `pending-verification`, `verified`, `superseded`. Put extra nuance in `status_detail`.
> Requires the Obsidian **Dataview** community plugin to render live tables.

## Pending Deployment Verification

```dataview
TABLE status_detail AS "Details", updated AS "Updated"
FROM ""
WHERE status = "pending-verification"
SORT updated DESC
```

## Implemented, Not Yet Verified

```dataview
TABLE status_detail AS "Details", updated AS "Updated"
FROM ""
WHERE status = "implemented"
SORT updated DESC
```

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Ticket-Index]]
- [[KB-Health-Check]]
