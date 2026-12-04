#!/usr/bin/env python3
"""Zero-dependency health check & staleness validator for Obsidian engineering knowledge bases.

Checks:
  1. WikiLink integrity (broken links, ambiguous links, duplicate filenames)
  2. Reachability from entry index (orphan page detection)
  3. Frontmatter completeness & date/status conventions
  4. Git-based Green / Yellow / Red staleness grading via `source_commit` + `source_paths`
  5. Secret / credential leak scanning (reports location & rule only, never echoes values)
  6. Active maintenance log size check (monthly rotation reminder)

Requires Python 3.9+ standard library only.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

IGNORED_DIRS = {".obsidian", ".git", ".trash", "node_modules", "__pycache__"}

ASSET_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".pdf",
    ".mp4",
    ".mov",
    ".webm",
    ".mp3",
    ".wav",
    ".canvas",
    ".excalidraw",
}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
GIT_HASH_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")
WIKILINK_RE = re.compile(r"(!?)\[\[([^\[\]\n]+)\]\]")

VALID_STATUSES = {
    # English
    "draft",
    "in-maintenance",
    "implemented",
    "pending-verification",
    "verified",
    "superseded",
    # Chinese
    "草稿",
    "维护中",
    "已实现",
    "待部署验证",
    "已验证",
    "已被替代",
}

NA_PREFIXES = ("n/a", "不适用", "none", "无")

INDEX_TYPES = {"索引", "index"}
SNAPSHOT_TYPES = {"需求", "排障", "评审", "feature", "issue", "troubleshooting", "review", "code-review"}
SNAPSHOT_STATUSES = {"已被替代", "superseded"}
SNAPSHOT_DIR_PREFIXES = ("04-", "05-", "06-")

PARAM_PREFIXES = (":", "$", "?", "{{", "%{", "@", "#")

PLACEHOLDER_SNIPPETS = (
    "your_",
    "your-",
    "example",
    "dummy",
    "changeme",
    "replace_me",
    "placeholder",
    "xxxx",
    "****",
    "<",
    "${",
    "sample",
    "test_only",
)

SECRET_RULES: List[Tuple[str, re.Pattern[str]]] = [
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("sk-api-key", re.compile(r"\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{20,}\b")),
    ("stripe-live-key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("jwt-token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    (
        "env-secret-assignment",
        re.compile(
            r"(?i)\b([A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|PASSWD|API_KEY|PRIVATE_KEY|ACCESS_KEY|CLIENT_SECRET)[A-Z0-9_]*)\s*=\s*[\"']?([^\s\"'`,;]{8,})[\"']?"
        ),
    ),
]


@dataclass
class Issue:
    severity: str  # "error" | "warning"
    code: str
    path: str
    message: str
    line: Optional[int] = None


@dataclass
class StalenessEntry:
    path: str
    grade: str  # "green" | "yellow" | "red" | "unknown"
    source_commit: str
    source_checked: str
    source_paths: List[str]
    changed_paths: List[str] = field(default_factory=list)
    note: str = ""
    scope: str = "evergreen"  # "evergreen" | "snapshot"


@dataclass
class AuditReport:
    kb_root: str
    entry_file: Optional[str]
    repo_root: Optional[str]
    repo_head: Optional[str]
    total_pages: int
    errors: List[Issue] = field(default_factory=list)
    warnings: List[Issue] = field(default_factory=list)
    staleness: List[StalenessEntry] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "kb_root": self.kb_root,
            "entry_file": self.entry_file,
            "repo_root": self.repo_root,
            "repo_head": self.repo_head,
            "total_pages": self.total_pages,
            "ok": self.ok,
            "summary": {
                "errors": len(self.errors),
                "warnings": len(self.warnings),
                "staleness": {
                    **{
                        grade: sum(1 for s in self.staleness if s.grade == grade)
                        for grade in ("green", "yellow", "red", "unknown")
                    },
                    "evergreen_red": sum(1 for s in self.staleness if s.grade == "red" and s.scope == "evergreen"),
                    "snapshot_red": sum(1 for s in self.staleness if s.grade == "red" and s.scope == "snapshot"),
                },
            },
            "errors": [asdict(i) for i in self.errors],
            "warnings": [asdict(i) for i in self.warnings],
            "staleness": [asdict(s) for s in self.staleness],
        }


def _strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """Parse lightweight YAML frontmatter using stdlib only."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text

    end_idx: Optional[int] = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: Dict[str, Any] = {}
    current_list_key: Optional[str] = None

    for raw_line in fm_lines:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if raw_line.startswith((" ", "\t")) and stripped.startswith("- "):
            if current_list_key is not None:
                item = _strip_quotes(stripped[2:])
                if isinstance(data.get(current_list_key), list):
                    data[current_list_key].append(item)
            continue

        current_list_key = None
        if ":" not in raw_line:
            continue
        key, raw_val = raw_line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()

        if val == "":
            data[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if not inner:
                data[key] = []
            else:
                data[key] = [_strip_quotes(part) for part in inner.split(",") if part.strip()]
        else:
            data[key] = _strip_quotes(val)

    return data, body


def strip_code_regions(markdown_body: str) -> str:
    """Replace fenced code blocks and inline code spans with spaces while preserving line count."""
    out_lines: List[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in markdown_body.splitlines():
        stripped = line.lstrip()
        if not in_fence:
            m = re.match(r"^(`{3,}|~{3,})", stripped)
            if m:
                in_fence = True
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                out_lines.append("")
                continue
            # Strip inline code spans on normal lines
            cleaned = re.sub(r"`[^`\n]+`", lambda match: " " * len(match.group(0)), line)
            out_lines.append(cleaned)
        else:
            if stripped.startswith(fence_char * fence_len) and stripped.strip(fence_char).strip() == "":
                in_fence = False
            out_lines.append("")

    return "\n".join(out_lines)


def extract_wikilinks(markdown_body: str) -> List[Tuple[int, bool, str]]:
    """Return list of (1-based line offset in body, is_embed, raw_target)."""
    cleaned = strip_code_regions(markdown_body)
    results: List[Tuple[int, bool, str]] = []
    for line_no, line in enumerate(cleaned.splitlines(), start=1):
        for match in WIKILINK_RE.finditer(line):
            is_embed = match.group(1) == "!"
            raw = match.group(2).strip()
            results.append((line_no, is_embed, raw))
    return results


def normalize_link_target(raw: str) -> str:
    """Extract target note name/path from [[target#heading|alias]]."""
    target = raw.split("|", 1)[0]
    target = target.split("#", 1)[0].strip()
    if target.endswith(".md"):
        target = target[:-3]
    return target


def is_na_value(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    low = value.strip().lower()
    return any(low.startswith(prefix) for prefix in NA_PREFIXES)


def is_ops_or_archive_page(rel_path: str) -> bool:
    parts = Path(rel_path).parts
    return any(part.startswith("90-") for part in parts)


def is_index_page(fm: Dict[str, Any]) -> bool:
    page_type = str(fm.get("type", "")).strip().lower()
    return page_type in INDEX_TYPES


def classify_staleness_scope(rel_path: str, fm: Dict[str, Any]) -> str:
    explicit = str(fm.get("staleness", "")).strip().lower()
    if explicit in {"snapshot", "快照"}:
        return "snapshot"
    if explicit in {"evergreen", "常青"}:
        return "evergreen"

    status = str(fm.get("status", "")).strip().lower()
    if status in SNAPSHOT_STATUSES:
        return "snapshot"

    page_type = str(fm.get("type", "")).strip().lower()
    if page_type in SNAPSHOT_TYPES:
        return "snapshot"

    parts = Path(rel_path).parts
    for part in parts[:-1]:
        low = part.lower()
        if any(part.startswith(prefix) for prefix in SNAPSHOT_DIR_PREFIXES) or "review" in low:
            return "snapshot"

    return "evergreen"


def is_maintenance_log_file(rel_path: str) -> bool:
    p = Path(rel_path)
    low_parts = [part.lower() for part in p.parts]
    if any("archive" in part or "归档" in part for part in low_parts[:-1]):
        return False
    name = p.name.lower()
    return ("maintenance-log" in name) or ("维护日志" in p.name)


def discover_markdown_files(kb_root: Path, ignore_patterns: Sequence[str]) -> List[Path]:
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(kb_root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS and not d.startswith("."))
        for fname in sorted(filenames):
            if not fname.endswith(".md"):
                continue
            full = Path(dirpath) / fname
            rel = full.relative_to(kb_root).as_posix()
            if any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(fname, pat) for pat in ignore_patterns):
                continue
            files.append(full)
    return files


def detect_entry_file(kb_root: Path, md_files: Sequence[Path], explicit_entry: Optional[str]) -> Optional[Path]:
    if explicit_entry:
        candidate = (kb_root / explicit_entry).resolve()
        if candidate.is_file():
            return candidate
        # Allow matching by filename stem
        for p in md_files:
            if p.name == explicit_entry or p.stem == explicit_entry:
                return p
        return None

    top_level = [p for p in md_files if p.parent == kb_root]
    zero_prefixed = sorted(p for p in top_level if p.name.startswith("00-"))
    if zero_prefixed:
        return zero_prefixed[0]
    for fallback in ("README.md", "index.md", "INDEX.md"):
        for p in top_level:
            if p.name == fallback:
                return p
    return None


def scan_secrets(rel_path: str, text: str) -> List[Issue]:
    findings: List[Issue] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for rule_name, pattern in SECRET_RULES:
            match = pattern.search(line)
            if not match:
                continue
            if rule_name == "env-secret-assignment":
                var_name = match.group(1)
                raw_value = match.group(2)
                value = raw_value.lower()
                if any(raw_value.startswith(prefix) for prefix in PARAM_PREFIXES):
                    continue
                if any(snippet in value for snippet in PLACEHOLDER_SNIPPETS):
                    continue
                if len(set(value)) <= 2:
                    continue
                findings.append(
                    Issue(
                        severity="error",
                        code="secret-leak",
                        path=rel_path,
                        line=line_no,
                        message=f"Potential secret value assigned to `{var_name}` (value redacted)",
                    )
                )
            else:
                findings.append(
                    Issue(
                        severity="error",
                        code="secret-leak",
                        path=rel_path,
                        line=line_no,
                        message=f"Potential credential matching `{rule_name}` detected (value redacted)",
                    )
                )
    return findings


def _run_git(repo_root: Path, args: Sequence[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def evaluate_git_staleness(
    repo_root: Path,
    pages_meta: Dict[str, Dict[str, Any]],
    include_dirty: bool = True,
) -> Tuple[Optional[str], List[StalenessEntry], List[Issue]]:
    warnings: List[Issue] = []
    rc, head_short, stderr = _run_git(repo_root, ["rev-parse", "--short", "HEAD"])
    if rc != 0:
        warnings.append(
            Issue(
                severity="warning",
                code="git-unavailable",
                path=str(repo_root),
                message=f"Could not inspect Git repository: {stderr or 'git rev-parse failed'}",
            )
        )
        return None, [], warnings

    _, head_full, _ = _run_git(repo_root, ["rev-parse", "HEAD"])
    entries: List[StalenessEntry] = []

    for rel_path, fm in sorted(pages_meta.items()):
        commit = fm.get("source_commit")
        checked = fm.get("source_checked", "")
        source_paths = fm.get("source_paths")

        if not isinstance(commit, str) or not commit or is_na_value(commit):
            continue
        if not isinstance(source_paths, list) or not source_paths:
            continue
        scope = classify_staleness_scope(rel_path, fm)
        if not GIT_HASH_RE.match(commit):
            note = "Invalid commit hash format"
            if re.match(r"^[0-9a-fA-F]{7,40}\b", commit) or any(
                kw in commit.lower() for kw in ("工作树", "dirty", "working tree")
            ):
                note = "Invalid commit hash format (keep 7-40 hex chars only; move working-tree notes to `status_detail`)"
            entries.append(
                StalenessEntry(
                    path=rel_path,
                    grade="unknown",
                    source_commit=commit,
                    source_checked=str(checked),
                    source_paths=source_paths,
                    note=note,
                    scope=scope,
                )
            )
            continue

        rc_cat, commit_full, _ = _run_git(repo_root, ["rev-parse", "--verify", f"{commit}^{{commit}}"])
        if rc_cat != 0:
            entries.append(
                StalenessEntry(
                    path=rel_path,
                    grade="unknown",
                    source_commit=commit,
                    source_checked=str(checked),
                    source_paths=source_paths,
                    note=f"Commit `{commit}` not found in repository",
                    scope=scope,
                )
            )
            continue

        changed: List[str] = []
        if commit_full != head_full:
            rc_diff, diff_out, _ = _run_git(repo_root, ["diff", "--name-only", f"{commit_full}..HEAD", "--", *source_paths])
            if rc_diff == 0 and diff_out:
                changed.extend(line.strip() for line in diff_out.splitlines() if line.strip())

        dirty_changed: List[str] = []
        if include_dirty:
            rc_status, status_out, _ = _run_git(repo_root, ["status", "--porcelain", "--", *source_paths])
            if rc_status == 0 and status_out:
                for line in status_out.splitlines():
                    if len(line) > 3:
                        dirty_changed.append(line[3:].strip())

        all_changed = sorted(set(changed + dirty_changed))
        if all_changed:
            note = "Working tree modified" if dirty_changed and not changed else "Source paths changed since source_commit"
            if dirty_changed and changed:
                note = "Source paths changed in commits and working tree"
            entries.append(
                StalenessEntry(
                    path=rel_path,
                    grade="red",
                    source_commit=commit,
                    source_checked=str(checked),
                    source_paths=source_paths,
                    changed_paths=all_changed,
                    note=note,
                    scope=scope,
                )
            )
        elif commit_full == head_full:
            entries.append(
                StalenessEntry(
                    path=rel_path,
                    grade="green",
                    source_commit=commit,
                    source_checked=str(checked),
                    source_paths=source_paths,
                    note="At current HEAD",
                    scope=scope,
                )
            )
        else:
            entries.append(
                StalenessEntry(
                    path=rel_path,
                    grade="yellow",
                    source_commit=commit,
                    source_checked=str(checked),
                    source_paths=source_paths,
                    note="Older commit, but listed source_paths unchanged",
                    scope=scope,
                )
            )

    return head_short, entries, warnings


def audit_kb(
    kb_root: Path,
    entry: Optional[str] = None,
    repo_root: Optional[Path] = None,
    ignore_patterns: Sequence[str] = (),
    max_log_kb: int = 80,
    include_dirty: bool = True,
) -> AuditReport:
    kb_root = kb_root.resolve()
    md_files = discover_markdown_files(kb_root, ignore_patterns)
    entry_path = detect_entry_file(kb_root, md_files, entry)

    report = AuditReport(
        kb_root=str(kb_root),
        entry_file=entry_path.relative_to(kb_root).as_posix() if entry_path else None,
        repo_root=str(repo_root.resolve()) if repo_root else None,
        repo_head=None,
        total_pages=len(md_files),
    )

    if not md_files:
        report.errors.append(
            Issue(severity="error", code="empty-kb", path=str(kb_root), message="No Markdown files found.")
        )
        return report

    if entry_path is None:
        report.errors.append(
            Issue(
                severity="error",
                code="missing-entry",
                path=str(kb_root),
                message="Entry page not found (expected `00-*.md`, `README.md`, or explicit `--entry`).",
            )
        )

    # Index by relative path (without .md) and by filename stem
    rel_to_path: Dict[str, Path] = {}
    stem_to_rels: Dict[str, List[str]] = defaultdict(list)
    for p in md_files:
        rel = p.relative_to(kb_root).as_posix()
        rel_to_path[rel] = p
        stem_to_rels[p.stem].append(rel)

    for stem, rels in sorted(stem_to_rels.items()):
        if len(rels) > 1:
            report.errors.append(
                Issue(
                    severity="error",
                    code="duplicate-filename",
                    path=", ".join(rels),
                    message=f"Duplicate filename stem `{stem}` causes ambiguous Obsidian WikiLinks.",
                )
            )

    graph: Dict[str, Set[str]] = defaultdict(set)
    pages_meta: Dict[str, Dict[str, Any]] = {}

    for rel, full_path in sorted(rel_to_path.items()):
        text = full_path.read_text(encoding="utf-8", errors="replace")
        fm, body = parse_frontmatter(text)

        # 1. Secret scanning (full raw file)
        report.errors.extend(scan_secrets(rel, text))

        # 2. Maintenance log rotation check
        if is_maintenance_log_file(rel):
            size_kb = full_path.stat().st_size / 1024.0
            if size_kb > max_log_kb:
                report.warnings.append(
                    Issue(
                        severity="warning",
                        code="oversized-maintenance-log",
                        path=rel,
                        message=f"Active maintenance log is {size_kb:.1f} KB (threshold: {max_log_kb} KB); consider monthly rotation into Log-Archive.",
                    )
                )

        # 3. Frontmatter validation
        if fm is None:
            report.errors.append(
                Issue(severity="error", code="missing-frontmatter", path=rel, message="Missing YAML frontmatter block.")
            )
        else:
            pages_meta[rel] = fm
            for req in ("tags", "type", "status", "updated"):
                val = fm.get(req)
                if val is None or val == "" or (isinstance(val, list) and not val):
                    report.errors.append(
                        Issue(
                            severity="error",
                            code="missing-frontmatter-field",
                            path=rel,
                            message=f"Missing required frontmatter field `{req}`.",
                        )
                    )

            updated = fm.get("updated")
            if isinstance(updated, str) and updated and not DATE_RE.match(updated):
                report.errors.append(
                    Issue(
                        severity="error",
                        code="invalid-date",
                        path=rel,
                        message=f"`updated` must use YYYY-MM-DD format (got `{updated}`).",
                    )
                )

            status = fm.get("status")
            if isinstance(status, str) and status and status.lower() not in VALID_STATUSES and status not in VALID_STATUSES:
                report.warnings.append(
                    Issue(
                        severity="warning",
                        code="non-standard-status",
                        path=rel,
                        message=f"Non-standard status `{status}`.",
                    )
                )

            source_checked = fm.get("source_checked")
            source_commit = fm.get("source_commit")
            source_paths = fm.get("source_paths")

            is_entry = entry_path is not None and full_path == entry_path
            exempt = is_entry or is_ops_or_archive_page(rel) or is_index_page(fm) or is_na_value(source_checked)

            if isinstance(source_checked, str) and source_checked and not is_na_value(source_checked):
                if not DATE_RE.match(source_checked):
                    report.errors.append(
                        Issue(
                            severity="error",
                            code="invalid-date",
                            path=rel,
                            message=f"`source_checked` must use YYYY-MM-DD or N/A (got `{source_checked}`).",
                        )
                    )

            if not exempt:
                if not source_checked:
                    report.errors.append(
                        Issue(
                            severity="error",
                            code="missing-source-field",
                            path=rel,
                            message="Code-fact page missing `source_checked` (or mark `N/A` if non-code page).",
                        )
                    )
                if not source_commit:
                    report.errors.append(
                        Issue(
                            severity="error",
                            code="missing-source-field",
                            path=rel,
                            message="Code-fact page missing `source_commit`.",
                        )
                    )
                if not isinstance(source_paths, list) or not source_paths:
                    report.errors.append(
                        Issue(
                            severity="error",
                            code="missing-source-field",
                            path=rel,
                            message="Code-fact page missing non-empty `source_paths`.",
                        )
                    )

        # 4. WikiLink parsing & resolution
        fm_line_offset = 0
        if fm is not None:
            fm_line_offset = len(text.splitlines()) - len(body.splitlines())

        for body_line_no, is_embed, raw_target in extract_wikilinks(body):
            target = normalize_link_target(raw_target)
            if not target:
                # Self heading link like [[#Section]]
                continue
            suffix = Path(target).suffix.lower()
            if is_embed and suffix in ASSET_EXTENSIONS:
                continue

            # Resolve exact relative path first
            exact_key = f"{target}.md"
            if exact_key in rel_to_path:
                graph[rel].add(exact_key)
                continue

            matches = stem_to_rels.get(target, [])
            if len(matches) == 1:
                graph[rel].add(matches[0])
            elif len(matches) == 0:
                report.errors.append(
                    Issue(
                        severity="error",
                        code="broken-wikilink",
                        path=rel,
                        line=fm_line_offset + body_line_no,
                        message=f"Broken WikiLink `[[{raw_target}]]` (target `{target}` not found).",
                    )
                )
            else:
                report.errors.append(
                    Issue(
                        severity="error",
                        code="ambiguous-wikilink",
                        path=rel,
                        line=fm_line_offset + body_line_no,
                        message=f"Ambiguous WikiLink `[[{raw_target}]]` matches: {', '.join(matches)}.",
                    )
                )

    # 5. Orphan page reachability (BFS from entry)
    if entry_path is not None:
        entry_rel = entry_path.relative_to(kb_root).as_posix()
        visited: Set[str] = {entry_rel}
        queue: deque[str] = deque([entry_rel])
        while queue:
            curr = queue.popleft()
            for nxt in graph.get(curr, set()):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)

        for rel in sorted(rel_to_path.keys()):
            if rel not in visited:
                report.errors.append(
                    Issue(
                        severity="error",
                        code="orphan-page",
                        path=rel,
                        message=f"Orphan page not reachable from entry `{entry_rel}`.",
                    )
                )

    # 6. Optional Git staleness check
    if repo_root is not None:
        head_short, staleness_entries, git_warnings = evaluate_git_staleness(
            repo_root.resolve(), pages_meta, include_dirty=include_dirty
        )
        report.repo_head = head_short
        report.staleness = staleness_entries
        report.warnings.extend(git_warnings)

    return report


def format_report_text(report: AuditReport, lang: str = "en") -> str:
    zh = lang.lower().startswith("zh")
    lines: List[str] = []

    if zh:
        lines.append("=== 知识库健康检查报告 ===")
        lines.append(f"知识库目录: {report.kb_root}")
        lines.append(f"入口页面  : {report.entry_file or '(未找到)'}")
        lines.append(f"扫描页面数: {report.total_pages}")
        if report.repo_root:
            lines.append(f"代码仓库  : {report.repo_root} (HEAD: {report.repo_head or 'N/A'})")
        lines.append(f"检查结果  : {'通过' if report.ok else '存在问题'}（错误 {len(report.errors)}，警告 {len(report.warnings)}）")
    else:
        lines.append("=== KB Health Check Report ===")
        lines.append(f"KB Root    : {report.kb_root}")
        lines.append(f"Entry Page : {report.entry_file or '(not found)'}")
        lines.append(f"Total Pages: {report.total_pages}")
        if report.repo_root:
            lines.append(f"Code Repo  : {report.repo_root} (HEAD: {report.repo_head or 'N/A'})")
        lines.append(f"Status     : {'PASS' if report.ok else 'FAIL'} ({len(report.errors)} errors, {len(report.warnings)} warnings)")

    if report.errors:
        lines.append("")
        lines.append("错误 (Errors):" if zh else "Errors:")
        for err in report.errors:
            loc = f"{err.path}:{err.line}" if err.line else err.path
            lines.append(f"  - [{err.code}] {loc} — {err.message}")

    if report.warnings:
        lines.append("")
        lines.append("警告 (Warnings):" if zh else "Warnings:")
        for warn in report.warnings:
            loc = f"{warn.path}:{warn.line}" if warn.line else warn.path
            lines.append(f"  - [{warn.code}] {loc} — {warn.message}")

    if report.staleness:
        lines.append("")
        order = {"red": 0, "unknown": 1, "yellow": 2, "green": 3}
        evergreen = [s for s in report.staleness if s.scope == "evergreen"]
        snapshots = [s for s in report.staleness if s.scope == "snapshot"]

        def _append_staleness_group(title_zh: str, title_en: str, group: List[StalenessEntry]) -> None:
            if not group:
                return
            counts = {g: sum(1 for s in group if s.grade == g) for g in ("red", "yellow", "green", "unknown")}
            if zh:
                lines.append(
                    f"{title_zh} (红={counts['red']}, 黄={counts['yellow']}, 绿={counts['green']}, 未知={counts['unknown']}):"
                )
            else:
                lines.append(
                    f"{title_en} (RED={counts['red']}, YELLOW={counts['yellow']}, GREEN={counts['green']}, UNKNOWN={counts['unknown']}):"
                )
            for s in sorted(group, key=lambda x: (order[x.grade], x.path)):
                tag = s.grade.upper()
                extra = f" | changed: {', '.join(s.changed_paths)}" if s.changed_paths else f" | {s.note}"
                lines.append(f"  - [{tag}] {s.path} (commit={s.source_commit}, checked={s.source_checked}){extra}")

        _append_staleness_group("来源时效分级 — 常青专题页", "Source Staleness — Evergreen Pages", evergreen)
        if evergreen and snapshots:
            lines.append("")
        _append_staleness_group(
            "来源时效分级 — 历史快照页（工单/评审/已替代，仅供参考）",
            "Source Staleness — Snapshot Pages (tickets/reviews/superseded, info only)",
            snapshots,
        )

    return "\n".join(lines)


def format_report_markdown(report: AuditReport, lang: str = "en") -> str:
    zh = lang.lower().startswith("zh")
    lines: List[str] = []
    if zh:
        lines.append("## 知识库健康检查报告")
        lines.append("")
        lines.append(
            f"- 共扫描 **{report.total_pages}** 篇 Markdown；入口页：`{report.entry_file or '未找到'}`。"
        )
        lines.append(
            f"- 错误：**{len(report.errors)}**，警告：**{len(report.warnings)}**。"
        )
    else:
        lines.append("## KB Health Check Report")
        lines.append("")
        lines.append(
            f"- Scanned **{report.total_pages}** Markdown pages; entry: `{report.entry_file or 'not found'}`."
        )
        lines.append(f"- Errors: **{len(report.errors)}**, Warnings: **{len(report.warnings)}**.")

    if report.errors:
        lines.append("")
        lines.append("### 错误" if zh else "### Errors")
        for err in report.errors:
            loc = f"`{err.path}:{err.line}`" if err.line else f"`{err.path}`"
            lines.append(f"- **[{err.code}]** {loc}: {err.message}")

    if report.warnings:
        lines.append("")
        lines.append("### 警告" if zh else "### Warnings")
        for warn in report.warnings:
            loc = f"`{warn.path}:{warn.line}`" if warn.line else f"`{warn.path}`"
            lines.append(f"- **[{warn.code}]** {loc}: {warn.message}")

    if report.staleness:
        order = {"red": 0, "unknown": 1, "yellow": 2, "green": 3}
        evergreen = [s for s in report.staleness if s.scope == "evergreen"]
        snapshots = [s for s in report.staleness if s.scope == "snapshot"]

        def _append_md_group(heading_zh: str, heading_en: str, group: List[StalenessEntry]) -> None:
            if not group:
                return
            lines.append("")
            lines.append(heading_zh if zh else heading_en)
            lines.append("")
            if zh:
                lines.append("| 分级 | 页面 | Commit | 上次核对 | 说明 |")
            else:
                lines.append("| Grade | Page | Commit | Checked | Notes |")
            lines.append("| --- | --- | --- | --- | --- |")
            for s in sorted(group, key=lambda x: (order[x.grade], x.path)):
                note = f"Changed: `{'`, `'.join(s.changed_paths)}`" if s.changed_paths else s.note
                lines.append(f"| **{s.grade.upper()}** | `{s.path}` | `{s.source_commit}` | `{s.source_checked}` | {note} |")

        _append_md_group("### 来源时效分级（常青专题页）", "### Source Staleness (Evergreen Pages)", evergreen)
        _append_md_group(
            "### 来源时效分级（历史快照页 — 仅供参考）",
            "### Source Staleness (Snapshot Pages — Info Only)",
            snapshots,
        )

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate Obsidian engineering knowledge base links, orphans, frontmatter, secrets, and Git staleness."
    )
    parser.add_argument("kb_root", help="Path to the Obsidian knowledge base folder.")
    parser.add_argument("--entry", default=None, help="Entry markdown file (auto-detects 00-*.md or README.md by default).")
    parser.add_argument("--repo", default=None, help="Optional path to the linked Git code repository for staleness checks.")
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        help="Filename or glob pattern to exclude (can be passed multiple times, e.g. --ignore 'Release Checklist.md').",
    )
    parser.add_argument(
        "--max-log-kb",
        type=int,
        default=80,
        help="Warn when an active maintenance log exceeds this size in KB (default: 80).",
    )
    parser.add_argument(
        "--no-dirty",
        action="store_true",
        help="Ignore uncommitted working-tree changes when computing Git staleness.",
    )
    parser.add_argument("--format", choices=("text", "markdown", "json"), default="text", help="Output format.")
    parser.add_argument("--lang", choices=("en", "zh"), default="en", help="Output language for text/markdown.")
    parser.add_argument(
        "--fail-on-red",
        action="store_true",
        help="Exit with non-zero status if any evergreen page is graded RED (stale).",
    )
    parser.add_argument(
        "--include-snapshot-red",
        action="store_true",
        help="When used with --fail-on-red, also fail if snapshot pages (tickets/reviews/superseded) are graded RED.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    kb_path = Path(args.kb_root)
    if not kb_path.is_dir():
        print(f"Error: KB directory does not exist: {kb_path}", file=sys.stderr)
        return 2

    repo_path = Path(args.repo) if args.repo else None
    if repo_path is not None and not repo_path.is_dir():
        print(f"Error: Repo directory does not exist: {repo_path}", file=sys.stderr)
        return 2

    report = audit_kb(
        kb_root=kb_path,
        entry=args.entry,
        repo_root=repo_path,
        ignore_patterns=args.ignore,
        max_log_kb=args.max_log_kb,
        include_dirty=not args.no_dirty,
    )

    if args.format == "json":
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print(format_report_markdown(report, lang=args.lang))
    else:
        print(format_report_text(report, lang=args.lang))

    has_red = any(
        s.grade == "red" and (args.include_snapshot_red or s.scope == "evergreen") for s in report.staleness
    )
    if not report.ok or (args.fail_on_red and has_red):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
