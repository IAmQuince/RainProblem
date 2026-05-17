"""Run Rain Problem diagnostics from a source checkout."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rain_problem.diagnostics import generate_diagnostic_report


def main() -> int:
    path = generate_diagnostic_report()
    print(f"Diagnostic report written: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
