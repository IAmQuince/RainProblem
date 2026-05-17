"""Check that a zip archive contains a single root folder matching its basename."""

from __future__ import annotations

import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "archive_name_audit_report.txt"


def audit(zip_path: Path) -> int:
    errors: list[str] = []
    lines = ["ARCHIVE NAME AUDIT REPORT", "=" * 72, f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}", f"archive: {zip_path}", ""]
    if not zip_path.exists():
        errors.append("archive does not exist")
    else:
        with zipfile.ZipFile(zip_path, "r") as zh:
            roots = sorted({name.split("/")[0] for name in zh.namelist() if "/" in name})
        expected = zip_path.stem
        lines.append(f"expected_root: {expected}")
        lines.append(f"roots_found: {roots}")
        if roots == [expected]:
            lines.append("PASS archive basename matches single internal root folder")
        else:
            errors.append("archive basename/internal root mismatch")
    lines += ["", "SUMMARY", "-" * 72, "SUMMARY: " + ("FAIL" if errors else "PASS")]
    for error in errors:
        lines.append("ERROR: " + error)
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT.read_text(encoding="utf-8"))
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python tools/archive_name_audit.py path/to/archive.zip")
        raise SystemExit(2)
    raise SystemExit(audit(Path(sys.argv[1])))
