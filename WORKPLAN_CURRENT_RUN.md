# WORKPLAN_CURRENT_RUN — Rain Problem R05

Package: `20260516_04_lfo-shapes`  
Revision: R05  
Version: 0.5.0

## Objective

Final pre-GitHub feature pass: add LFO automation, profile persistence, live statistics, classroom affordances, and custom obstacle shapes while preserving the no-auto-install launcher policy.

## Scope

- Add automation channels for selected simulation variables.
- Add profile JSON save/load helpers and GUI menu actions.
- Add statistics counters, statistics CSV export, and per-shape hit tracking.
- Add rectangle/circle/polygon custom shapes with point-click polygon drawing in the dockable GUI.
- Add classroom mode with grid/legend/lesson notes/explainable statistics.
- Keep headless simulation and tests runnable without GUI dependencies.
- Keep primary launchers and diagnostics inspect/report/launch only.

## Acceptance

Run `run_full_validation.bat` or, from a shell with Python available:

```bash
set PYTHONPATH=src
python -m compileall src tests tools
python -m pytest
python tools/run_all_audits.py
python -m rain_problem --headless --frames 300
python -m rain_problem --diagnostics
```

Main launchers must not create a virtual environment, upgrade pip, or install packages.

## Launcher-policy audit

The Launcher-policy audit is mandatory for this sprint. It must pass before handoff and confirms that primary launchers do not contain forbidden pip, venv, download, or upgrade commands.
