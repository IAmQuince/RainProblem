"""Run the Rain Problem local audit suite without installing anything."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "run_all_audits_report.txt"
COMMANDS = [
    [sys.executable, "tools/structure_audit.py"],
    [sys.executable, "tools/dependency_audit.py"],
    [sys.executable, "tools/launcher_policy_audit.py"],
    [sys.executable, "tools/feature_inventory_check.py"],
    [sys.executable, "tools/requirements_trace_audit.py"],
    [sys.executable, "tools/repo_health_audit.py"],
    [sys.executable, "tools/secret_scan_lite.py"],
    [sys.executable, "tools/run_headless_smoke.py", "--frames", "300"],
]


def main() -> int:
    lines = ["RUN ALL AUDITS REPORT", "=" * 72, f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}", f"package_root: {ROOT}", "policy: no dependency installation", ""]
    failures = []
    for cmd in COMMANDS:
        lines.append("COMMAND: " + " ".join(cmd))
        proc = subprocess.run(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        lines.append(proc.stdout.rstrip())
        lines.append(f"RETURN_CODE: {proc.returncode}")
        lines.append("-" * 72)
        if proc.returncode:
            failures.append(" ".join(cmd))
    lines.append("SUMMARY: " + ("FAIL" if failures else "PASS"))
    for failure in failures:
        lines.append("FAILED: " + failure)
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT.read_text(encoding="utf-8"))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
