"""Unit and integration tests for scripts/check_kb.py."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_kb  # noqa: E402


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


class TestCheckKB(unittest.TestCase):
    def test_demo_vaults_pass_cleanly(self) -> None:
        for vault_name in ("demo-vault-en", "demo-vault-zh"):
            vault_dir = REPO_ROOT / "examples" / vault_name
            report = check_kb.audit_kb(vault_dir)
            self.assertTrue(report.ok, f"{vault_name} failed with errors: {report.errors}")
            self.assertEqual(len(report.warnings), 0, f"{vault_name} had warnings: {report.warnings}")
            self.assertEqual(report.total_pages, 15)

    def test_broken_wikilink_and_code_block_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kb = Path(tmp)
            _write(
                kb / "00-Index.md",
                """---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---

# Index

- [[Valid-Page]]
- [[Missing-Page]]

```markdown
- [[Ignored-Inside-Fence]]
```

Inline code `[[Ignored-Inside-Inline-Code]]` should also be ignored.
""",
            )
            _write(
                kb / "Valid-Page.md",
                """---
tags: [demo]
type: reference
status: verified
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: abc1234
source_paths:
  - src/app.ts
---

# Valid Page

Back to [[00-Index|Home]] and [[00-Index#Index]].
""",
            )
            report = check_kb.audit_kb(kb)
            codes = [(e.code, e.message) for e in report.errors]
            self.assertEqual(len(codes), 1)
            self.assertEqual(codes[0][0], "broken-wikilink")
            self.assertIn("Missing-Page", codes[0][1])

    def test_orphan_detection_and_ignore_pattern(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kb = Path(tmp)
            _write(
                kb / "00-Index.md",
                """---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---
# Index
""",
            )
            _write(
                kb / "Release-Checklist.md",
                """---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---
# Standalone checklist
""",
            )
            report_default = check_kb.audit_kb(kb)
            self.assertTrue(any(e.code == "orphan-page" and "Release-Checklist.md" in e.path for e in report_default.errors))

            report_ignored = check_kb.audit_kb(kb, ignore_patterns=["Release-Checklist.md"])
            self.assertTrue(report_ignored.ok, f"Unexpected errors: {report_ignored.errors}")

    def test_duplicate_filename_and_ambiguous_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kb = Path(tmp)
            _write(
                kb / "00-Index.md",
                """---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---
- [[Overview]]
""",
            )
            for folder in ("01-A", "02-B"):
                _write(
                    kb / folder / "Overview.md",
                    """---
tags: [demo]
type: reference
status: verified
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---
# Overview
""",
                )
            report = check_kb.audit_kb(kb)
            error_codes = {e.code for e in report.errors}
            self.assertIn("duplicate-filename", error_codes)
            self.assertIn("ambiguous-wikilink", error_codes)

    def test_secret_scanner_flags_real_values_but_allows_placeholders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kb = Path(tmp)
            # Construct fake secret patterns dynamically so static scanners on test files stay clean
            fake_aws = "AKIA" + "1234567890ABCDEF"
            fake_env = "PAYMENT_WEBHOOK_SECRET=" + "live_real_secret_value_987654"
            _write(
                kb / "00-Index.md",
                f"""---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---

Safe variable mention: `PAYMENT_WEBHOOK_SECRET`
Safe placeholder: `API_KEY=your_api_key_here`
Unsafe AWS: {fake_aws}
Unsafe env: {fake_env}
""",
            )
            report = check_kb.audit_kb(kb)
            secret_errors = [e for e in report.errors if e.code == "secret-leak"]
            self.assertEqual(len(secret_errors), 2)
            # Ensure actual secret values are NEVER echoed back
            for err in secret_errors:
                self.assertNotIn(fake_aws, err.message)
                self.assertNotIn("live_real_secret_value_987654", err.message)

    def test_git_staleness_green_yellow_red_and_dirty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            kb = base / "kb"
            repo.mkdir()
            kb.mkdir()

            _git(repo, "init")
            _git(repo, "config", "user.email", "demo@example.com")
            _git(repo, "config", "user.name", "Demo User")

            _write(repo / "src" / "a.ts", "export const a = 1;\n")
            _write(repo / "src" / "b.ts", "export const b = 1;\n")
            _write(repo / "src" / "c.ts", "export const c = 1;\n")
            _git(repo, "add", ".")
            _git(repo, "commit", "-m", "init")
            c1 = _git(repo, "rev-parse", "--short", "HEAD")

            # Modify b.ts in commit 2 (leaves a.ts untouched -> Yellow, b.ts changed -> Red)
            _write(repo / "src" / "b.ts", "export const b = 2;\n")
            _git(repo, "add", ".")
            _git(repo, "commit", "-m", "update b")
            c2 = _git(repo, "rev-parse", "--short", "HEAD")

            # Dirty edit on c.ts in working tree
            _write(repo / "src" / "c.ts", "export const c = 2;\n")

            _write(
                kb / "00-Index.md",
                """---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---
- [[Page-Yellow]]
- [[Page-Red]]
- [[Page-Green]]
- [[Page-Dirty-Red]]
""",
            )
            _write(
                kb / "Page-Yellow.md",
                f"""---
tags: [demo]
type: reference
status: verified
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: {c1}
source_paths:
  - src/a.ts
---
# Yellow
""",
            )
            _write(
                kb / "Page-Red.md",
                f"""---
tags: [demo]
type: reference
status: verified
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: {c1}
source_paths:
  - src/b.ts
---
# Red
""",
            )
            _write(
                kb / "Page-Green.md",
                f"""---
tags: [demo]
type: reference
status: verified
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: {c2}
source_paths:
  - src/b.ts
---
# Green
""",
            )
            _write(
                kb / "Page-Dirty-Red.md",
                f"""---
tags: [demo]
type: reference
status: verified
updated: 2026-11-18
source_checked: 2026-11-18
source_commit: {c2}
source_paths:
  - src/c.ts
---
# Dirty Red
""",
            )

            report = check_kb.audit_kb(kb, repo_root=repo)
            self.assertTrue(report.ok, f"Unexpected errors: {report.errors}")
            grades = {s.path: s.grade for s in report.staleness}
            self.assertEqual(grades["Page-Yellow.md"], "yellow")
            self.assertEqual(grades["Page-Red.md"], "red")
            self.assertEqual(grades["Page-Green.md"], "green")
            self.assertEqual(grades["Page-Dirty-Red.md"], "red")

            # Verify JSON & Markdown serialization
            as_json = json.loads(json.dumps(report.to_dict()))
            self.assertEqual(as_json["summary"]["staleness"]["red"], 2)
            md_zh = check_kb.format_report_markdown(report, lang="zh")
            self.assertIn("来源时效分级", md_zh)

    def test_oversized_maintenance_log_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kb = Path(tmp)
            _write(
                kb / "00-Index.md",
                """---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---
- [[KB-Maintenance-Log]]
""",
            )
            _write(
                kb / "90-KB-Ops" / "KB-Maintenance-Log.md",
                """---
tags: [demo]
type: reference
status: in-maintenance
updated: 2026-11-18
source_checked: N/A
source_commit: N/A
---
"""
                + ("- log entry line\n" * 400),
            )
            report = check_kb.audit_kb(kb, max_log_kb=2)
            self.assertTrue(report.ok)
            self.assertTrue(any(w.code == "oversized-maintenance-log" for w in report.warnings))


if __name__ == "__main__":
    unittest.main()
