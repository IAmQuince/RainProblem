"""Lightweight local secret scan for text files."""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "secret_scan_lite_report.txt"
SKIP_DIRS = {".git", "dist", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
TEXT_EXT = {".md", ".py", ".json", ".yml", ".yaml", ".txt", ".cff", ".bat", ".cmd", ".ps1", ".gitignore", ".gitattributes", ".editorconfig"}
PATTERNS = [
    ("private_key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA |)?PRIVATE KEY-----")),
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("generic_secret_assignment", re.compile(r"(?i)\b(api[_-]?key|secret|token|password)\b\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{24,}")),
]


def should_scan(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if any(part in SKIP_DIRS for part in rel.parts):
        return False
    return path.name in {".gitignore", ".gitattributes", ".editorconfig"} or path.suffix.lower() in TEXT_EXT


def main() -> int:
    hits: list[str] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or not should_scan(path):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for name, pattern in PATTERNS:
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                hits.append(f"{path.relative_to(ROOT).as_posix()}:{line}: {name}")
    lines = ["SECRET SCAN LITE REPORT", "=" * 72, f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}", ""]
    if hits:
        lines.extend("FAIL " + h for h in hits)
    else:
        lines.append("PASS no configured secret-like patterns found")
    lines += ["", "SUMMARY", "-" * 72, "SUMMARY: " + ("FAIL" if hits else "PASS")]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT.read_text(encoding="utf-8"))
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
