"""Dependency audit for Rain Problem."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    result = {
        "python": sys.version.replace("\n", " "),
        "required_runtime_dependencies": [],
        "optional_runtime_dependencies": {
            "PySide6_gui": importlib.util.find_spec("PySide6") is not None,
            "pygame_classic": importlib.util.find_spec("pygame") is not None,
            "pytest_dev": importlib.util.find_spec("pytest") is not None,
        },
        "status": "PASS",
        "note": "PySide6 and pygame are optional extras. Headless tests intentionally pass without them.",
    }
    report = root / "reports" / "dependency_audit_report.txt"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(report.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
