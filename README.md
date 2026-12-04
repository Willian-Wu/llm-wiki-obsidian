# llm-wiki-obsidian

**English** | [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20(zero--deps)-green.svg)](./scripts/check_kb.py)
[![Agents](https://img.shields.io/badge/Agents-Antigravity%20%7C%20Codex%20%7C%20Claude%20Code%20%7C%20Cursor-purple.svg)](./docs/en/multi-agent-setup.md)

> **Turn Obsidian into verified long-term engineering memory for AI coding agents — without doc drift, token bloat, or secret leaks.**

---

## Why This Playbook?

Most engineering wikis rot within months, and stale docs are actively harmful once AI coding agents rely on them. At the same time, without persistent memory, AI agents waste time rediscovering the same architecture boundaries, auth rules, and bug histories on every task.

This repository packages a battle-tested workflow built on one golden rule:

> **Treat your Obsidian Wiki as long-term project memory, and treat your live code repository as the ultimate source of truth.**

Instead of dumping docs inside your code repo or pasting raw chat logs into notes, this playbook combines:
1. **Reusable Agent Skills** (`SKILL.md` + `agents/openai.yaml`, English & Chinese editions)
2. **Dual-Layer Repo Wiring** (`AGENTS.md` in code repo + external Obsidian Vault)
3. **Anti-Doc-Drift Mechanisms** (`Source Map`, Cross-Cutting Impact Matrix, Git-based Green / Yellow / Red staleness grading)
4. **Zero-Dependency Validator CLI** (`scripts/check_kb.py`) for links, orphans, frontmatter, secrets, log size, and Git staleness
5. **Ready-to-Open Demo Vaults** (`examples/demo-vault-en` & `examples/demo-vault-zh`)

---

## Visual Preview

| Knowledge Graph (`00-Entry` + 15 interlinked notes) | Live Pending Verification Board (Obsidian `Dataview`) |
| :---: | :---: |
| ![Obsidian Graph View](./assets/graph-view.png) | ![Pending Verification Dashboard](./assets/dataview-dashboard.png) |

> Opened directly from [`examples/demo-vault-zh`](./examples/demo-vault-zh) in Obsidian with frontmatter properties and the **Dataview** community plugin rendering live `pending-verification` tickets.

---

## End-to-End Workflow

```mermaid
flowchart LR
    A["1. Start Task"] --> B["Read 00-Entry Index"]
    B --> C["Follow Relevant WikiLinks"]
    C --> D["Verify Against Live Code (rg / reads)"]
    D --> E["Implement & Run Tests"]
    E --> F{"Reusable Verified Knowledge?"}
    F -- "No" --> G["Skip (No Filler Notes)"]
    F -- "Yes" --> H["Update Closest Page or Create"]
    H --> I["Sync Index, Source Map & Maintenance Log"]
    I --> J["Weekly Audit: check_kb.py + Git Staleness"]
```

---

## Core Maintenance Techniques

| Technique | What Problem It Solves | Where to See It |
| --- | --- | --- |
| **External Vault + `AGENTS.md` Pointer** | Keeps wikis out of code PRs and feature branches while telling agents exact paths, pitfalls, and red lines. | [templates/AGENTS.en.example.md](./templates/AGENTS.en.example.md) |
| **3-Hop Progressive Disclosure** | Saves tokens by reading only `Entry -> Relevant WikiLinks -> Targeted Source` instead of stuffing the whole vault into context. | [skills/en/.../SKILL.md](./skills/en/project-knowledge-maintainer/SKILL.md) |
| **Source Map + Cross-Cutting Matrix** | Maps `Page <-> Code Paths <-> Staleness Signals` and flags which pages must be re-checked when shared layers (auth, app bootstrap, migrations) change. | [demo-vault-en/90-KB-Ops/Source-Map.md](./examples/demo-vault-en/90-KB-Ops/Source-Map.md) |
| **Git Green / Yellow / Red Grading** | Uses `git diff <source_commit>..HEAD -- <source_paths>` to detect real drift and forbids mechanically bumping `source_checked`. | [scripts/check_kb.py](./scripts/check_kb.py) |
| **Two-Sentence Ticket Rule** | Keeps every ticket note scannable with two standalone sentences (`Problem` & `Final Solution`) and honest `Not yet determined` markers. | [demo-vault-en/04-Features-and-Changes/ORD-101](./examples/demo-vault-en/04-Features-and-Changes/ORD-101-Idempotent-Order-Checkout.md) |
| **Obsidian Dataview Status Board** | Uses a normalized `status` enum + `status_detail` to auto-track `implemented` and `pending-verification` tickets. | [demo-vault-en/90-KB-Ops/Pending-Verification.md](./examples/demo-vault-en/90-KB-Ops/Pending-Verification.md) |
| **Monthly Maintenance Log Rotation** | Archives older append-only logs into `Log-Archive/` once the active log exceeds ~80 KB to avoid context bloat. | [demo-vault-en/90-KB-Ops/KB-Maintenance-Log.md](./examples/demo-vault-en/90-KB-Ops/KB-Maintenance-Log.md) |
| **Multi-Model Review Isolation** *(optional)* | Separates write permissions for `06-Code-Reviews/` when using one model for coding and another for independent reviews. | [docs/en/methodology.md](./docs/en/methodology.md) |

---

## 5-Minute Quick Start

### 1. Clone & Preview the Demo Vault in Obsidian
```bash
git clone https://github.com/Willian-Wu/llm-wiki-obsidian.git
cd llm-wiki-obsidian
```
Open `examples/demo-vault-en` (or `examples/demo-vault-zh`) as a Vault in Obsidian to see the numbered folder hierarchy, WikiLink graph, Source Map, and Dataview dashboard in action.

### 2. Install the Skill for Your AI Agent
Copy either the English (`skills/en/project-knowledge-maintainer`) or Chinese (`skills/zh-CN/project-knowledge-maintainer`) skill folder:

```bash
# Google Antigravity
mkdir -p ~/.gemini/config/skills
cp -R skills/en/project-knowledge-maintainer ~/.gemini/config/skills/

# OpenAI Codex
mkdir -p ~/.codex/skills
cp -R skills/en/project-knowledge-maintainer ~/.codex/skills/

# Claude Code
mkdir -p ~/.claude/skills
cp -R skills/en/project-knowledge-maintainer ~/.claude/skills/
```

See [docs/en/multi-agent-setup.md](./docs/en/multi-agent-setup.md) for project-scoped installs and Cursor instructions.

### 3. Add a Pointer in Your Code Repository
Copy [templates/AGENTS.en.example.md](./templates/AGENTS.en.example.md) to your code repo root as `AGENTS.md` (or `CLAUDE.md` / `GEMINI.md`) and fill in your Vault path and repo-specific pitfalls.

### 4. Run the Zero-Dependency Health Check CLI

```bash
# Validate the included demo vault
python3 scripts/check_kb.py examples/demo-vault-en

# Validate your own Vault + Git staleness grading
python3 scripts/check_kb.py /path/to/your/kb --repo /path/to/your/code-repo

# Output Markdown ready for KB-Health-Check.md or KB-Maintenance-Log.md
python3 scripts/check_kb.py /path/to/your/kb --repo /path/to/your/code-repo --format markdown
```

### 5. Bootstrap Your Own Project KB
Paste the bootstrap prompt from [docs/en/prompts.md](./docs/en/prompts.md) into your AI coding agent.

---

## Repository Structure

```text
llm-wiki-obsidian/
├── README.md                                  # English overview (this file)
├── README.zh-CN.md                            # Chinese overview
├── LICENSE                                    # MIT License
├── .gitignore
├── assets/
│   ├── graph-view.png                         # Obsidian Graph View preview
│   └── dataview-dashboard.png                 # Pending Verification Dataview preview
├── docs/
│   ├── en/
│   │   ├── methodology.md                     # Deep-dive playbook & anti-doc-drift design
│   │   ├── multi-agent-setup.md               # Antigravity / Codex / Claude Code / Cursor setup
│   │   └── prompts.md                         # Copy-paste prompt cookbook
│   └── zh-CN/
│       ├── methodology.md
│       ├── multi-agent-setup.md
│       └── prompts.md
├── skills/
│   ├── en/project-knowledge-maintainer/       # English Skill (SKILL.md + templates + openai.yaml)
│   └── zh-CN/project-knowledge-maintainer/    # Chinese Skill (SKILL.md + templates + openai.yaml)
├── templates/
│   ├── AGENTS.en.example.md                   # Repo-side pointer template (EN)
│   └── AGENTS.zh-CN.example.md                # Repo-side pointer template (ZH)
├── scripts/
│   └── check_kb.py                            # Zero-dep KB health & Git staleness validator
├── tests/
│   └── test_check_kb.py                       # Unit & integration tests for check_kb.py
└── examples/
    ├── demo-vault-en/                         # Fictional acme-orders-api Obsidian Vault (EN, 15 pages)
    └── demo-vault-zh/                         # Fictional acme-orders-api Obsidian Vault (ZH, 15 pages)
```

---

## Anti-Patterns to Avoid

| Anti-Pattern | Why It Hurts | What to Do Instead |
| --- | --- | --- |
| Dumping the KB inside your code repo | Pollutes PRs, breaks across feature branches, loses cross-repo Obsidian links | Keep an external Vault + tiny `AGENTS.md` pointer in the repo |
| Mechanically bumping `source_checked` / `source_commit` | Creates "new date, stale claim" traps that mislead both humans and agents | Refresh `source_checked` only after reading live code; edit `updated` alone for formatting |
| Saving raw AI chat logs or unverified guesses | Turns long-term memory into noisy, low-trust clutter | Save only verified behavior, root causes, decisions, and repeatable runbooks |
| Creating empty stub pages for mentioned tickets | Generates orphan/noise notes that bloat indexes | Create one primary page only for tickets that produce reusable knowledge |
| Pasting `.env` values, tokens, or PII into notes | Leaks secrets into cloud-synced Vaults | Document variable names, risk types, and code locations only; run `check_kb.py` regularly |

---

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## License

[MIT](./LICENSE)
