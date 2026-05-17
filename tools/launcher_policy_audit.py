"""Audit Windows launch/run scripts for forbidden automatic environment modification."""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "launcher_policy_audit_report.txt"

FORBIDDEN_PATTERNS = [
    ("pip_install", re.compile(r"\bpip\s+install\b", re.IGNORECASE)),
    ("pip_download", re.compile(r"\bpip\s+download\b", re.IGNORECASE)),
    ("pip_wheel", re.compile(r"\bpip\s+wheel\b", re.IGNORECASE)),
    ("upgrade_pip", re.compile(r"--upgrade\s+pip|pip\s+install\s+-U\s+pip", re.IGNORECASE)),
    ("create_venv", re.compile(r"\b(?:python|py)\s+(?:-3\s+)?-m\s+venv\b|\bvirtualenv\b", re.IGNORECASE)),
    ("activate_venv", re.compile(r"(?:^|[\\/])\.venv[\\/].*activate", re.IGNORECASE)),
]

ALLOWED_PREFIXES = (
    "optional_install_",
    "optional_create_venv_",
)

SCRIPT_GLOBS = ["*.bat", "*.cmd", "*.ps1"]


def is_allowed_script(path: Path) -> bool:
    return path.name.startswith(ALLOWED_PREFIXES)


def scan_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits: list[str] = []
    for name, pattern in FORBIDDEN_PATTERNS:
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            hits.append(f"{path.relative_to(ROOT).as_posix()}:{line}: {name}: {match.group(0)!r}")
    return hits


def main() -> int:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "LAUNCHER POLICY AUDIT REPORT",
        "=" * 72,
        f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"package_root: {ROOT}",
        "policy: main launchers and diagnostics inspect/report/launch only; installs are allowed only in optional_install_* or optional_create_venv_* scripts",
        "",
    ]
    errors: list[str] = []
    warnings: list[str] = []
    scripts: list[Path] = []
    for glob in SCRIPT_GLOBS:
        scripts.extend(sorted(ROOT.glob(glob)))
    for path in sorted(set(scripts)):
        hits = scan_file(path)
        if hits and not is_allowed_script(path):
            errors.extend(hits)
            lines.append(f"FAIL {path.name}")
            for hit in hits:
                lines.append(f"  {hit}")
        elif hits:
            lines.append(f"PASS {path.name} contains install/env commands but is explicitly optional")
        else:
            lines.append(f"PASS {path.name}")
    # Convenience check for stale phrasing in primary launchers.
    for path in [ROOT / "launch_rain_problem.bat", ROOT / "launch_classic_pygame.bat", ROOT / "launch_dockable_gui.bat", ROOT / "run_diagnostics.bat"]:
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            if "install" in text and "nothing was installed" not in text and "does not install" not in text:
                warnings.append(f"{path.name} contains the word install; review wording for ambiguity")
    lines += ["", "WARNINGS", "-" * 72]
    if warnings:
        lines.extend("WARN " + w for w in warnings)
    else:
        lines.append("PASS no ambiguous primary-launcher wording warnings")
    lines += ["", "SUMMARY", "-" * 72, "SUMMARY: " + ("FAIL" if errors else "PASS")]
    for error in errors:
        lines.append("ERROR: " + error)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT.read_text(encoding="utf-8"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
