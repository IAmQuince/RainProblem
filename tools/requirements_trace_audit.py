"""Check that requirement IDs are represented in acceptance and traceability docs."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "requirements_trace_audit_report.txt"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def main() -> int:
    catalog = json.loads(read(ROOT / "requirements" / "requirements_catalog.json") or "{\"requirements\":[]}")
    reqs = catalog.get("requirements", [])
    trace = read(ROOT / "REQUIREMENTS_TRACEABILITY_MATRIX.md")
    acceptance = read(ROOT / "ACCEPTANCE_TEST_PLAN.md")
    errors: list[str] = []
    ids = [r.get("id") for r in reqs if isinstance(r, dict)]
    if len(ids) != len(set(ids)):
        errors.append("duplicate requirement IDs")
    for req in reqs:
        if not isinstance(req, dict):
            continue
        rid = req.get("id", "")
        verification = req.get("verification", "")
        if rid and rid not in trace:
            errors.append(f"{rid} missing from REQUIREMENTS_TRACEABILITY_MATRIX.md")
        if verification and verification not in acceptance:
            errors.append(f"{rid} verification {verification} missing from ACCEPTANCE_TEST_PLAN.md")
    lines = ["REQUIREMENTS TRACE AUDIT REPORT", "=" * 72, f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}", ""]
    if errors:
        lines.extend("FAIL " + e for e in errors)
    else:
        lines.append(f"PASS all {len(ids)} requirements have required traceability references")
    lines += ["", "SUMMARY", "-" * 72, "SUMMARY: " + ("FAIL" if errors else "PASS")]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT.read_text(encoding="utf-8"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
