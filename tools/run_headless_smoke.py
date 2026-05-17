"""Run a headless smoke test from a source checkout."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rain_problem.settings import load_settings
from rain_problem.simulation import run_headless_simulation


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=300)
    args = parser.parse_args(argv)
    settings = load_settings()
    summary = run_headless_simulation(settings, frames=args.frames)
    text = json.dumps(summary, indent=2, sort_keys=True)
    report = ROOT / "reports" / "headless_smoke_report.txt"
    report.parent.mkdir(parents=True, exist_ok=True)
    status = "PASS" if summary["frames"] == args.frames else "FAIL"
    report.write_text(status + "\n" + text + "\n", encoding="utf-8")
    print(report.read_text(encoding="utf-8"))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
