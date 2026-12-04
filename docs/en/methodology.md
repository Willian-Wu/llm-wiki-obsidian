# Deep-Dive Methodology: Keeping an Engineering Knowledge Base Alive

[简体中文](../zh-CN/methodology.md) | **English**

Most engineering wikis die within three months because they are treated as static write-once documentation. When AI coding agents enter the workflow, stale documentation becomes actively dangerous: an agent will confidently follow an outdated note and introduce bugs.

This methodology turns an **Obsidian Vault + AI Skill + Git Verification** into a self-healing engineering memory system.

---

## 1. Why Keep the Knowledge Base Outside the Code Repository?

Putting a living engineering wiki inside your Git code repo creates friction:

- **PR pollution**: Routine troubleshooting notes, Dataview dashboards, and weekly audit logs clutter code diffs and trigger CI pipelines.
- **Branch fragmentation**: Knowledge captured on a feature branch disappears when you switch branches or gets lost in squash merges.
- **Tooling loss**: Obsidian's Graph View, backlinks, Canvas, and Dataview work best in a dedicated Vault that can span multiple repos (backend, mobile, infra).

**Rule**: Keep the Vault external, and keep a tiny `AGENTS.md` pointer inside the code repository.

---

## 2. Dual-Layer Configuration: `AGENTS.md` + `SKILL.md`

Instead of stuffing every rule into one giant prompt, split responsibilities cleanly:

| Layer | Location | What Belongs Here | Change Frequency |
| --- | --- | --- | --- |
| **Repo Config (`AGENTS.md`)** | Root of each code repo | Exact Vault path, repo-specific pitfalls (e.g., lint flags, migration rules), skip triggers (e.g., pure read-only Q&A), security & write-isolation red lines | Changes when project conventions change |
| **Reusable Skill (`SKILL.md`)** | Global or workspace skills dir | Universal 8-step workflow, save/skip criteria, frontmatter schema, staleness rules, health-check procedure | Stable across all your projects |

---

## 3. Progressive Disclosure for Context Efficiency

Dumping 50 Markdown pages into an agent's context burns tokens and degrades reasoning accuracy. Enforce a **3-hop retrieval funnel**:

1. **Hop 1 — Entry Index**: Always read `00-Project-Knowledge-Base.md` first (a concise table of contents).
2. **Hop 2 — Selective WikiLinks**: Open only the 1–3 pages directly tied to the current task. Search the Vault only if the index lacks a matching topic.
3. **Hop 3 — Source Verification**: Before relying on any claim in the KB, verify it against live code using `rg` and narrow file reads.

**Verification Priority Ladder:**
1. Current working tree source code and tests
2. Database migrations, configs, and deployment manifests
3. Knowledge base pages
4. README, historical PR descriptions, and verbal notes

---

## 4. The Anti-Doc-Drift Trifecta

Documentation rots when nobody knows *which* pages were invalidated by a code change. Solve this with three interlocking mechanisms:

### A. Structured Source Metadata
Every code-fact page records:
- `updated`: Date of the last edit to the note (can change for formatting/wording).
- `source_checked`: Date the note's claims were last verified against source code.
- `source_commit`: Short Git commit hash at verification time.
- `source_paths`: Exact files or directories backing the claims on this page.

> **Anti-pattern**: Never mechanically bump `source_checked` or `source_commit` when fixing typos or running a routine sweep without reading the code. "New date, old claim" is worse than an obviously old date.

### B. Source Map & Cross-Cutting Impact Matrix (`90-KB-Ops/Source-Map.md`)
Maintain two lookup tables:
1. **Page-to-Code Mapping**: `Knowledge Page | Primary Code Sources | Staleness Signals`
2. **Cross-Cutting Impact Matrix**: Maps shared infrastructure files (e.g., `app.module.ts`, auth guards, global interceptors, cron schedulers) to every domain page that must be re-checked when those shared files change.

### C. Git-Based Green / Yellow / Red Staleness Grading
Use `git diff <source_commit>..HEAD -- <source_paths>` (automated by `scripts/check_kb.py`) to classify every code-fact page objectively:

- **Green**: `source_commit` equals `HEAD`, or none of `source_paths` changed since `source_commit`.
- **Yellow**: `source_commit` is behind `HEAD`, but none of `source_paths` changed. Safe to trust; refresh opportunistically next time you touch this topic.
- **Red**: One or more `source_paths` changed since `source_commit`, or the page conflicts with the working tree. **Must re-verify before relying on it.**

---

## 5. Two-Sentence Ticket Rule & Dataview State Machine

Ticket notes easily bloat into unreadable investigation logs. Enforce two disciplines:

1. **One Actionable Ticket = One Primary Page**: Prefixed with the ticket ID (e.g., `ORD-101-...`). Features go in `04-Features-and-Changes`, bugs in `05-Issues-and-Troubleshooting`. Never create empty pages for tickets merely mentioned in passing.
2. **Two-Sentence Summary**: Every ticket page maintains two standalone sentences under `Problem & Final Solution`:
   - **Problem**: One plain sentence describing the user/system issue or requirement gap.
   - **Final Solution**: One plain sentence describing the final landed fix. If unresolved, write `"Not yet determined"` plus the next evidence required — never disguise a TODO as done.

Pair this with a normalized `status` enum (`draft`, `in-maintenance`, `implemented`, `pending-verification`, `verified`, `superseded`) + optional `status_detail`. An Obsidian **Dataview** dashboard (`Pending-Verification.md`) then automatically surfaces every implemented-but-unverified or awaiting-deploy item.

---

## 6. Maintenance Log Rotation

An append-only `KB-Maintenance-Log.md` is essential for auditability, but after a few months of active AI-assisted engineering it can easily exceed 150–200 KB. If an agent reads the whole log during maintenance, it wastes tens of thousands of tokens.

**Practice**:
- Keep only the current month (or entries under ~80 KB) in `90-KB-Ops/KB-Maintenance-Log.md`.
- Move older entries monthly into `90-KB-Ops/Log-Archive/KB-Log-YYYY-MM.md`.
- `scripts/check_kb.py` automatically warns when your active maintenance log crosses the size threshold.

---

## 7. Multi-Model Collaboration & Write Isolation (Optional)

Many engineers now use one model family for day-to-day feature implementation and another model family for independent code reviews.

If you archive reviews in `06-Code-Reviews/`, declare explicit **write boundaries** in `AGENTS.md` and `SKILL.md`:
- Restrict `06-Code-Reviews/` and `[[Code-Review-Index]]` to the designated reviewer model for reviews it actually executed.
- Prohibit other models from fabricating or transcribing reviews into that folder.
- Link from the ticket's primary page to the review note using a WikiLink (`[[ORD-101-Code-Review]]`) so both perspectives stay connected without overwriting each other.

---

## 8. Security & Privacy Red Lines

An engineering KB often sits in cloud-synced Obsidian Vaults (iCloud, Obsidian Sync, Git). Enforce zero tolerance for secret leakage:
- **Never store**: `.env` values, API keys, OAuth tokens, passwords, private keys, customer/user PII, or raw production payloads.
- **Allowed**: Environment variable *names* (e.g., `STRIPE_WEBHOOK_SECRET`), secret loading mechanisms, risk classifications, and code paths.
- Run `scripts/check_kb.py` periodically to catch accidental credential patterns before they linger.
