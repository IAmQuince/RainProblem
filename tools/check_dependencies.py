"""Inspect Rain Problem optional dependencies without installing anything."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "dependency_check_report.txt"

OPTIONAL = {
    "PySide6": "dockable Qt GUI",
    "pygame": "classic Pygame frontend",
    "pytest": "test runner",
    "PyInstaller": "optional Windows executable build",
}


def module_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def main() -> int:
    status = {name: {"available": module_available(name), "purpose": purpose} for name, purpose in OPTIONAL.items()}
    result = {
        "python": sys.version.replace("\n", " "),
        "executable": sys.executable,
        "package_root": str(ROOT),
        "policy": "Inspection only. This tool never installs, downloads, upgrades pip, or creates a virtual environment.",
        "optional_dependencies": status,
        "can_run_headless": True,
        "can_run_classic_pygame": status["pygame"]["available"],
        "can_run_dockable_gui": status["PySide6"]["available"],
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(REPORT.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
