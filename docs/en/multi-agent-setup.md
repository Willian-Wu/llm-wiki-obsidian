# Multi-Agent Setup Guide

[简体中文](../zh-CN/multi-agent-setup.md) | **English**

This playbook ships a standard `SKILL.md` + `agents/openai.yaml` bundle that works out of the box across major AI coding agents with minimal setup.

---

## 1. Choose Your Skill Language

- **English Skill**: `skills/en/project-knowledge-maintainer/`
- **Chinese Skill (简体中文)**: `skills/zh-CN/project-knowledge-maintainer/`

Both share the same skill identifier (`project-knowledge-maintainer`) so all commands and `AGENTS.md` references stay consistent.

---

## 2. Install by AI Tool

| Tool | Global Skill Path | Project-Scoped Skill Path | Repo Pointer File |
| --- | --- | --- | --- |
| **Antigravity** | `~/.gemini/config/skills/project-knowledge-maintainer/` | `<repo>/.agents/skills/project-knowledge-maintainer/` | `AGENTS.md` or `GEMINI.md` |
| **OpenAI Codex** | `~/.codex/skills/project-knowledge-maintainer/` | `<repo>/.agents/skills/project-knowledge-maintainer/` | `AGENTS.md` (auto-reads `agents/openai.yaml`) |
| **Claude Code** | `~/.claude/skills/project-knowledge-maintainer/` | `<repo>/.claude/skills/project-knowledge-maintainer/` | `CLAUDE.md` |
| **Cursor** | Copy core workflow into Cursor User Rules | `<repo>/.cursor/rules/project-kb.mdc` | `.cursor/rules/` or `AGENTS.md` |

### Quick Copy Example (macOS / Linux)

```bash
# Antigravity (global, English edition)
mkdir -p ~/.gemini/config/skills
cp -R skills/en/project-knowledge-maintainer ~/.gemini/config/skills/

# Codex (global, English edition)
mkdir -p ~/.codex/skills
cp -R skills/en/project-knowledge-maintainer ~/.codex/skills/

# Claude Code (global, English edition)
mkdir -p ~/.claude/skills
cp -R skills/en/project-knowledge-maintainer ~/.claude/skills/
```

---

## 3. Connect Your Code Repository

1. Copy [templates/AGENTS.en.example.md](../../templates/AGENTS.en.example.md) to `<your-code-repo>/AGENTS.md` (or merge the **Knowledge Base & Hard Boundaries** section into your existing `AGENTS.md` / `CLAUDE.md` / `GEMINI.md`).
2. Replace `/path/to/your/Obsidian-Vault/...` with the real path to your Vault's entry file.
3. Add 3–5 non-obvious repository pitfalls (lint flags, migration commands, auth guards) so the agent avoids common mistakes immediately.

---

## 4. Configure Obsidian

1. Open your Vault (or try opening `examples/demo-vault-en` right away to preview the structure).
2. *(Recommended)* Install the community plugin **Dataview** so `90-KB-Ops/Pending-Verification.md` renders live tables automatically.
3. If you sync your Vault with Git, add `.obsidian/workspace.json`, `.obsidian/workspace-mobile.json`, and `.obsidian/cache` to `.gitignore` so personal pane layouts never create merge conflicts.

---

## 5. Run the Local Validator (`scripts/check_kb.py`)

Requires only Python 3.9+ (zero third-party packages):

```bash
# Structure, links, frontmatter, secrets, and log size
python3 scripts/check_kb.py /path/to/your/kb-folder

# Include Git-based Green / Yellow / Red staleness analysis
python3 scripts/check_kb.py /path/to/your/kb-folder --repo /path/to/your/code-repo

# Export Markdown report ready to paste into KB-Health-Check.md
python3 scripts/check_kb.py /path/to/your/kb-folder --repo /path/to/your/code-repo --format markdown
```
