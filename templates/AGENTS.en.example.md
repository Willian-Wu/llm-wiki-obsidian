# <Project Name> (`AGENTS.md` Example)

> Place a tailored version of this file at the root of your **code repository** (`AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`).
> Keep **project-specific paths, pitfalls, and red lines** here, while letting `project-knowledge-maintainer` handle the reusable workflow.

Short description of the repository (e.g., ACME Orders Backend — active integration branch is `develop`, production is `main`).

## Non-Obvious Pitfalls

- **Lint scope**: `npm run lint` runs `--fix` across the whole repo; prefer `npx eslint <changed-files>` for targeted checks.
- **Database migrations**: After changing an entity, generate a migration under `src/migrations/` instead of relying on auto-sync.
- **Validation & auth**: Global request validation strips undecorated DTO fields; any public route must be explicitly added to the auth guard allowlist.

## Knowledge Base & Hard Boundaries

- For non-trivial tasks involving business logic, troubleshooting, architecture, APIs, data models, or deployment, use the `project-knowledge-maintainer` skill to consult and maintain `/path/to/your/Obsidian-Vault/Projects/acme-orders-api/00-Project-Knowledge-Base.md` (skip for quick read-only Q&A).
- **Red Lines**:
  - Never write `.env` values, API keys, tokens, passwords, customer PII, or production payloads into the knowledge base.
  - *(Optional multi-model boundary)* `06-Code-Reviews/` and `[[Code-Review-Index]]` are write-restricted to the designated independent reviewer model for reviews it actually performed.
