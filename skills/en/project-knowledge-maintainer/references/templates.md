# Knowledge Base Starter Templates

Use these templates to bootstrap a new project knowledge base under `<KB-Root>/`.

---

## 1. Entry Index: `00-Project-Knowledge-Base.md`

```markdown
---
tags:
  - project-slug
  - index
type: reference
status: in-maintenance
updated: YYYY-MM-DD
source_checked: N/A (index page)
source_commit: N/A
---

# <Project Name> Knowledge Base

> Long-term engineering memory for `<project-slug>`. Live source code is always the ultimate source of truth.

- **Code Repository**: `<local-path-or-git-url>`
- **Source Map**: [[Source-Map]]
- **Ticket Index**: [[Ticket-Index]]
- **Pending Verification**: [[Pending-Verification]]
- **Health Check**: [[KB-Health-Check]]
- **Maintenance Log**: [[KB-Maintenance-Log]]

## 01-Project-Overview

- [[Architecture-and-Modules]]
- [[Local-Dev-and-Deployment]]

## 02-APIs-and-Contracts

- [[REST-API-Guide]]

## 03-Core-Modules

- _(Add domain-specific topic pages here)_

## 04-Features-and-Changes

- [[Ticket-Index]]

## 05-Issues-and-Troubleshooting

- _(Add verified troubleshooting notes here)_

## 90-KB-Ops

- [[Source-Map]]
- [[KB-Health-Check]]
- [[Ticket-Page-Template]]
- [[Pending-Verification]]
- [[KB-Maintenance-Log]]
```

---

## 2. Source Map: `90-KB-Ops/Source-Map.md`

```markdown
---
tags:
  - project-slug
  - knowledge-maintenance
type: reference
status: in-maintenance
updated: YYYY-MM-DD
source_checked: YYYY-MM-DD
source_commit: short-git-hash
---

# Source Map

## Page-to-Code Mapping

| Knowledge Page | Primary Code Sources | Staleness Signals |
| --- | --- | --- |
| [[Architecture-and-Modules]] | `src/main.ts`, `src/app.module.ts`, `package.json` | New top-level modules, global providers, or bootstrap changes |
| [[REST-API-Guide]] | `src/modules/**/controller/*.ts`, `src/modules/**/dto/*.ts` | Added/removed routes, DTO validation, or response contract changes |

## Cross-Cutting Impact Matrix

| Code Area Changed | Must Re-Check Pages |
| --- | --- |
| `src/app.module.ts`, `src/main.ts` | [[Architecture-and-Modules]], [[REST-API-Guide]] |
| `src/guards/**`, auth middleware | [[Architecture-and-Modules]], [[REST-API-Guide]] |
| `src/migrations/**`, entities | [[Architecture-and-Modules]], relevant domain pages |

## Verification Priority

1. Current working tree source code and tests.
2. Migrations, configuration, and deployment files.
3. Knowledge base pages.
4. README, old PR descriptions, and verbal discussions.

## Secret Boundary

Variable names, secret-loading mechanisms, and risk locations are allowed. Never store `.env` values, API keys, tokens, passwords, PII, or production payloads.
```

---

## 3. Ticket Page Template: `90-KB-Ops/Ticket-Page-Template.md`

```markdown
---
tags:
  - project-slug
  - ticket
type: feature | troubleshooting
status: in-maintenance
ticket_id: PROJ-101
updated: YYYY-MM-DD
source_checked: YYYY-MM-DD
source_commit: short-git-hash
source_paths:
  - src/path/to/changed-file.ts
---

# PROJ-101 Ticket Title

## One-Line Summary

One verified sentence stating the feature outcome or bug resolution.

## Problem & Final Solution

- **Problem:** One plain sentence describing the user/system issue or requirement gap.
- **Final Solution:** One plain sentence describing the landed solution (if unresolved, write `"Not yet determined"` plus the next evidence needed).

## Key Changes

- User- or client-visible behavior changes.
- API, schema, or internal implementation changes.

## Verification & Status

Record exact commands run (lint, typecheck, unit/integration tests, manual checks) and explicitly note any unverified scope.

## Context & Decisions

Keep only the rationale and trade-offs needed to understand why this approach was chosen.

## Code Paths

- `src/path/to/file.ts` (`symbolName`): short explanation.

## Related Pages

- [[00-Project-Knowledge-Base]]
```

---

## 4. Pending Verification Dashboard: `90-KB-Ops/Pending-Verification.md`

```markdown
---
tags:
  - project-slug
  - knowledge-maintenance
type: reference
status: in-maintenance
updated: YYYY-MM-DD
source_checked: N/A (ops page)
source_commit: N/A
---

# Pending Verification

> Standard `status` values: `draft`, `in-maintenance`, `implemented`, `pending-verification`, `verified`, `superseded`. Put extra nuance in `status_detail`.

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
```

---

## 5. Health Check Checklist: `90-KB-Ops/KB-Health-Check.md`

```markdown
---
tags:
  - project-slug
  - knowledge-maintenance
type: reference
status: in-maintenance
updated: YYYY-MM-DD
source_checked: N/A (ops page)
source_commit: N/A
---

# KB Health Check

## On Every Update

- New page is reachable from [[00-Project-Knowledge-Base]] or a topic page.
- Every WikiLink resolves to a unique Markdown file; zero orphan pages.
- Frontmatter includes `tags`, `type`, `status`, `updated`; code-fact pages also include `source_checked`, `source_commit`, `source_paths`.
- One primary topic per page; no copy-pasted duplicates.
- Every `verified` claim is backed by live code, tests, or runtime evidence.
- Zero `.env` values, secrets, tokens, passwords, PII, or production payloads.
- Changed code files checked against [[Source-Map]] staleness signals.

## Weekly / Periodic Audit

1. Verify every ticket page in [[Ticket-Index]] has clean, non-contradictory Problem & Final Solution sentences.
2. Run `git diff <source_commit>..HEAD -- <source_paths>` (or `scripts/check_kb.py`) to classify staleness:
   - **Green**: `source_commit` is HEAD or `source_paths` unchanged.
   - **Yellow**: Older commit, `source_paths` unchanged — refresh next time touched.
   - **Red**: `source_paths` changed since `source_commit` — re-verify before relying on it.
3. Scan for broken links, orphan pages, missing frontmatter, and accidental secret values.
4. Rotate [[KB-Maintenance-Log]] into `90-KB-Ops/Log-Archive/KB-Log-YYYY-MM.md` if it exceeds ~80 KB.
5. Append the audit scope, fixes, and open items to [[KB-Maintenance-Log]].
```

---

## 6. Maintenance Log: `90-KB-Ops/KB-Maintenance-Log.md`

```markdown
---
tags:
  - project-slug
  - knowledge-maintenance
type: reference
status: in-maintenance
updated: YYYY-MM-DD
source_checked: N/A (ops page)
source_commit: N/A
---

# KB Maintenance Log

> Append-only log of knowledge base updates and periodic health audits. Archive older months to `90-KB-Ops/Log-Archive/KB-Log-YYYY-MM.md` when the file exceeds ~80 KB.

## YYYY-MM-DD

- **Change**: Bootstrapped project knowledge base structure.
- **Source**: Initial repository baseline (`<short-hash>`).
- **Checks**: 0 broken WikiLinks, 0 orphan pages, 0 secret leaks.
```
