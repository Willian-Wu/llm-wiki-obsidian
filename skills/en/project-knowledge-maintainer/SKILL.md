---
name: project-knowledge-maintainer
description: >-
  Maintain a long-term engineering knowledge base in an Obsidian / Markdown Wiki alongside a source code repository. Use when implementing features, investigating bugs, reviewing code, changing APIs/schemas/auth/deployment, initializing a project KB, or running periodic KB health checks; consult existing knowledge first and persist verified, reusable conclusions afterward.
---

# Project Knowledge Maintainer

Treat the Obsidian / Markdown Wiki as **long-term project memory**, and treat the **current code repository** as the final source of truth for actual runtime behavior.

## Locations & Initialization

Before reading or writing knowledge, locate three paths (check `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or `.agents/` in the repository first; ask the user if undeclared):

- **Code Repository**: Current workspace or user-specified project repo.
- **Knowledge Base Root**: An Obsidian Vault subdirectory **outside** the code repository. Never copy the entire KB into the code repo.
- **Single Entry Point**: `00-Project-Knowledge-Base.md` (or `00-<Project>-Knowledge-Base.md`) at the KB root.

If the KB directory is not initialized yet, offer to bootstrap it using [templates.md](./references/templates.md).

If the KB directory cannot be read or written (e.g. sandboxed or missing mount), proceed with the engineering task and explicitly report that KB maintenance was skipped and why.

## Workflow

1. **Read the entry point first** when starting a non-trivial project task (skip for pure one-off read-only Q&A).
2. **Follow links selectively**: Only open pages reachable via WikiLinks relevant to the task; search the KB only when the index has no matching topic.
3. **Verify against source code**: Before citing any implementation claim, check the live codebase with targeted reads or exact text search (`rg`). When the KB conflicts with the current working tree, **source code wins**.
4. **Complete and verify** the requested engineering work according to its risk level.
5. **Evaluate reusability**: Decide whether the outcome produces verified, reusable long-term knowledge.
6. **Update before creating**: Prefer updating the closest existing page; create a new page only when no matching topic exists.
7. **Sync indexes & metadata**: Link new pages from the entry point, update `updated` / `source_checked` / `source_commit` / `source_paths`, update `[[Source-Map]]` if code boundaries changed, and append an entry to `[[KB-Maintenance-Log]]`.
8. **Report clearly**: Tell the user which pages were created or updated. If nothing is worth persisting, do not create filler notes.

## What to Save vs. Skip

**Save:**

- Newly confirmed code behavior, core call chains, or system boundaries;
- Verified bug symptoms, blast radius, root cause, fix, and test/runtime verification;
- Changes to APIs, DTOs/schemas, auth/permissions, database migrations, core configs, or deployment protocols;
- Architecture and product decisions with their trade-offs and rationale;
- Repeatable diagnostic commands, data migrations, or recovery runbooks;
- Key implementation paths from completed features that accelerate future work.

**Do NOT save:**

- Unverified guesses, abandoned hypotheses, ephemeral task status, or raw chat transcripts;
- Verbose terminal logs, mechanical refactors, or content already covered on another page;
- `.env` values, API keys, tokens, passwords, PII/user data, or production payloads.

> [!NOTE]
> Recording variable names, risk types, and code locations for secrets is allowed; copying actual secret values is strictly forbidden.

## Directory Structure

Organize pages using a clean numbered taxonomy (customize `03-*` to your domain):

- `01-Project-Overview`: Architecture, module boundaries, data model, external dependencies, local dev & deployment.
- `02-APIs-and-Contracts`: REST/RPC/GraphQL endpoints, DTOs, auth, permissions, client contracts.
- `03-Core-Modules`: Core business domains and critical subsystems (split by domain as the project grows).
- `04-Features-and-Changes`: Requirements, feature implementations, behavior changes, and ADRs.
- `05-Issues-and-Troubleshooting`: Verified bugs, security findings, incidents, and recovery procedures.
- `06-Code-Reviews` *(optional)*: Major PR or cross-model code review archives and index.
- `90-KB-Ops`: Source Map, templates, Dataview tracking dashboards, health check checklist, and append-only maintenance log (+ monthly archives).
- `99-Inbox`: Temporary holding area only when a page truly cannot be classified yet.

Connect pages with WikiLinks (`[[Page-Name]]`) instead of duplicating explanations across pages.

## Writing, Metadata & Staleness Rules

- Keep one primary topic per page; clearly separate **verified facts**, **constraints**, **decisions**, and **open questions**.
- Preserve valid existing content; avoid unrelated rewrites.
- Use `YYYY-MM-DD` for `updated` and `source_checked`. Code-fact pages must include `source_commit` (short Git hash) and `source_paths`.
- Never claim tests passed unless tests were actually executed.
- **Verification priority**: (1) live working tree code & tests -> (2) migrations, configs & deploy files -> (3) KB pages -> (4) README, old PR descriptions, or verbal notes.

### Standard Frontmatter

```yaml
---
tags:
  - project-slug
  - topic-tag
type: troubleshooting | feature | reference | architecture | review
status: draft | in-maintenance | implemented | pending-verification | verified | superseded
status_detail: Optional short note when pending deployment or partial verification
updated: YYYY-MM-DD
source_checked: YYYY-MM-DD
source_commit: short-git-hash
source_paths:
  - src/path/to/module
---
```

- Refresh `source_checked` and `source_commit` **only** after verifying the relevant code paths. Do not bump them mechanically during formatting edits (update `updated` alone).
- Troubleshooting pages should follow: `Summary`, `Symptoms & Blast Radius`, `Root Cause`, `Code Paths`, `Fix`, `Verification`, `Reusable Diagnostics`, `Related Pages`.

## Ticket / Issue Maintenance (Optional)

When using Linear, Jira, or GitHub Issues:

- Maintain **one primary page per actionable ticket**, prefixed with the ticket ID (e.g., `ORD-101-...`): features in `04-Features-and-Changes`, bugs in `05-Issues-and-Troubleshooting`. Reuse or rename existing pages; never create empty stubs for tickets only mentioned in passing.
- **Two-Sentence Rule**: Every ticket page must include two standalone sentences under `Problem & Final Solution` — one describing the problem/gap and one describing the final landed solution (do not cram root cause or logs into these two sentences; if unresolved, explicitly state `"Not yet determined"` and required next evidence).
- Keep `[[Ticket-Index]]` in sync whenever a ticket page changes. See [templates.md](./references/templates.md) for the ticket template and Dataview `Pending-Verification` dashboard.

## Multi-Model Review Isolation (Optional)

If your team uses separate models for implementation vs. independent code review, enforce write-boundary rules in `AGENTS.md` (e.g., restricting `06-Code-Reviews/` to the designated reviewer model) so review records stay attributable and uncontaminated.

## Periodic Audits, Source Map & Log Rotation

- Maintain `90-KB-Ops/Source-Map.md` with two tables: **Page-to-Code Mapping** (page, primary code paths, staleness signals) and **Cross-Cutting Impact Matrix** (shared entrypoints/guards/schedulers -> pages that must be re-checked).
- Grade staleness using `git diff <source_commit>..HEAD -- <source_paths>`:
  - **Green**: `source_commit` is HEAD or listed `source_paths` have zero diff.
  - **Yellow**: Commit is older, but listed paths did not change — refresh next time the topic is touched.
  - **Red**: Listed paths changed since `source_commit` or conclusions conflict with live code — verify and update before relying on the page.
- During weekly or periodic audits, follow `90-KB-Ops/KB-Health-Check.md` (or run `scripts/check_kb.py` if available), fix only evidence-backed issues, and append the audit summary to `[[KB-Maintenance-Log]]`.
- **Log Rotation**: When `KB-Maintenance-Log.md` grows large (e.g., > 80 KB or > 1 month of dense entries), archive older entries into `90-KB-Ops/Log-Archive/KB-Log-YYYY-MM.md` so agents do not waste context window reading historical logs.
