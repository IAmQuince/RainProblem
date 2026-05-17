"""Command-line entry point for Rain Problem."""

from __future__ import annotations

import argparse
import json

from .app import run_app, run_headless
from .constants import APP_NAME, REVISION, __version__
from .diagnostics import generate_diagnostic_report
from .settings import load_settings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=f"{APP_NAME} simulation")
    parser.add_argument("--settings", help="Path to JSON settings file", default=None)
    parser.add_argument("--gui", choices=["auto", "qt", "pygame"], default="auto", help="Graphical frontend to launch")
    parser.add_argument("--headless", action="store_true", help="Run without graphics")
    parser.add_argument("--frames", type=int, default=300, help="Headless frame count")
    parser.add_argument("--diagnostics", action="store_true", help="Write diagnostic report and exit")
    parser.add_argument("--version", action="store_true", help="Print version and exit")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(f"{APP_NAME} {__version__} {REVISION}")
        return 0
    settings = load_settings(args.settings)
    if args.diagnostics:
        path = generate_diagnostic_report(args.settings)
        print(f"Diagnostic report written: {path}")
        return 0
    if args.headless:
        summary = run_headless(settings, frames=args.frames)
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0
    return run_app(settings, gui=args.gui, settings_path=args.settings)


if __name__ == "__main__":
    raise SystemExit(main())
