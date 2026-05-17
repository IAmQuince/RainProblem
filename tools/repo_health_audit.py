"""GitHub-readiness audit for the Rain Problem package."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "repo_health_audit_report.txt"
REQUIRED = [
    "README.md", "README_START_HERE.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md", "SAFETY.md", "SUPPORT.md", "NOTICE.md", "CITATION.cff", "LICENSE",
    ".gitignore", ".gitattributes", ".editorconfig", "pyproject.toml",
    ".github/PULL_REQUEST_TEMPLATE.md", ".github/dependabot.yml", ".github/workflows/ci.yml", ".github/workflows/package_audit.yml", ".github/workflows/release_dry_run.yml",
    ".github/ISSUE_TEMPLATE/package_regression.yml", ".github/ISSUE_TEMPLATE/safety_or_security_review.yml",
    "tools/launcher_policy_audit.py", "tools/secret_scan_lite.py", "tools/requirements_trace_audit.py",
]
CONTENT = [
    ("README.md", "Nothing is installed automatically"),
    ("SECURITY.md", "Main launchers and diagnostics"),
    ("SAFETY.md", "Optional install scripts"),
    ("WORKPLAN_CURRENT_RUN.md", "Launcher-policy audit"),
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def main() -> int:
    errors: list[str] = []
    lines = ["REPO HEALTH AUDIT REPORT", "=" * 72, f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}", ""]
    for rel in REQUIRED:
        path = ROOT / rel
        if path.exists() and path.stat().st_size > 0:
            lines.append(f"PASS {rel}")
        else:
            msg = f"missing or empty: {rel}"
            lines.append("FAIL " + msg); errors.append(msg)
    lines.append("")
    for rel, needle in CONTENT:
        if needle in read(ROOT / rel):
            lines.append(f"PASS {rel} contains {needle!r}")
        else:
            msg = f"{rel} missing content {needle!r}"
            lines.append("FAIL " + msg); errors.append(msg)
    lines += ["", "SUMMARY", "-" * 72, "SUMMARY: " + ("FAIL" if errors else "PASS")]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT.read_text(encoding="utf-8"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
