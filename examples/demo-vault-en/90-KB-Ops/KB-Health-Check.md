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

# KB Health Check

## On Every Update

- New page is reachable from [[00-Project-Knowledge-Base]] or a topic page.
- Every WikiLink resolves to a unique Markdown file; zero orphan pages.
- Frontmatter includes `tags`, `type`, `status`, `updated`; code-fact pages include `source_checked`, `source_commit`, `source_paths`.
- Every `verified` claim is backed by code, tests, or runtime results.
- Zero `.env` values, secrets, tokens, passwords, PII, or production payloads.
- Changed code files checked against [[Source-Map]] staleness signals.

## Weekly Audit

1. Verify every ticket in [[Ticket-Index]] has clear, non-contradictory **Problem** and **Final Solution** sentences.
2. Grade staleness using `git diff <source_commit>..HEAD -- <source_paths>` (or `scripts/check_kb.py`):
   - **Green**: `source_commit` is HEAD or listed `source_paths` have zero diff.
   - **Yellow**: Older commit, listed paths unchanged — refresh opportunistically when touched.
   - **Red**: Listed paths changed since `source_commit` — verify before relying on the note.
3. Review [[Pending-Verification]] and close items that passed staging/prod verification.
4. Rotate [[KB-Maintenance-Log]] into `90-KB-Ops/Log-Archive/` when it exceeds ~80 KB.
5. Append the audit summary to [[KB-Maintenance-Log]].

## Sample Audit Result (2026-11-18)

- 15 Markdown pages scanned: 0 broken WikiLinks, 0 ambiguous links, 0 orphan pages, 0 secret leaks.
- 1 ticket (`ORD-101`) tracked as `pending-verification` in [[Pending-Verification]].
- Archived October entries to [[KB-Log-2026-10]].

## Related Pages

- [[00-Project-Knowledge-Base]]
- [[Source-Map]]
- [[KB-Maintenance-Log]]
