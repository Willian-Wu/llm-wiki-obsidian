# Prompt Cookbook

[简体中文](../zh-CN/prompts.md) | **English**

Copy-paste prompts for every stage of your knowledge base lifecycle.

---

## 1. Bootstrap a Knowledge Base from an Existing Repository

```text
Use project-knowledge-maintainer to bootstrap a new Obsidian knowledge base for this repository at:
/path/to/your/Obsidian-Vault/Projects/<project-name>

1. Inspect the repository entry points, modules, routes/APIs, data models, auth guards, and deployment config.
2. Create the initial directory structure, 00-Project-Knowledge-Base.md, 01-Project-Overview pages, 02-APIs-and-Contracts, and 90-KB-Ops (Source-Map, KB-Health-Check, Ticket-Page-Template, Pending-Verification, KB-Maintenance-Log).
3. Record the current HEAD short commit hash and exact source_paths on every code-fact page.
4. Do not copy any .env values, secrets, or production data.
```

---

## 2. Feature Implementation or Bug Investigation with KB Loop

```text
Use project-knowledge-maintainer for ticket ORD-105: <brief task description>.

1. Read the KB entry index and relevant pages first, then verify all assumptions against live source code.
2. Implement and verify the fix/feature with tests.
3. Update or create the single primary page for ORD-105 with the Two-Sentence Problem & Final Solution summary, exact verification evidence, Source-Map updates, and a KB-Maintenance-Log entry.
```

---

## 3. Weekly Health Check & Staleness Audit

```text
Run a weekly knowledge base health audit using project-knowledge-maintainer:

1. Execute `python3 scripts/check_kb.py "<KB_ROOT>" --repo "<REPO_ROOT>" --format markdown`.
2. Inspect every Red (stale) page by reading the live diff in the listed source_paths and update only claims backed by current source code.
3. Verify all ticket pages in [[Ticket-Index]] follow the Two-Sentence Problem & Final Solution rule and keep unverified items in pending status.
4. Fix any broken WikiLinks, orphan pages, missing frontmatter, or secret findings.
5. Do NOT mechanically bump source_checked/source_commit on pages you did not verify against code.
6. Append the audit summary to [[KB-Maintenance-Log]].
```

---

## 4. Rotate an Oversized Maintenance Log

```text
Check the size of 90-KB-Ops/KB-Maintenance-Log.md.
If it exceeds 80 KB (or spans multiple months), move entries from completed months into 90-KB-Ops/Log-Archive/KB-Log-YYYY-MM.md, link the archive files from the top of KB-Maintenance-Log.md, and verify zero broken WikiLinks afterward.
```

---

## 5. Independent Multi-Model Code Review Archive

```text
Review my current branch diff against main from an independent reviewer perspective (correctness, edge cases, security, migrations, concurrency).
After completing the review, archive the verified findings under 06-Code-Reviews/, update [[Code-Review-Index]], and add a WikiLink from the corresponding ticket page without duplicating the full review text.
```
