# Rain Problem

Rain Problem is an educational collision-prediction simulation that grew from the original Pygame rain prototype into a structured, testable, GitHub-ready package.

This R05 package adds a final pre-GitHub feature pass:

- LFO-style automation for selected simulation variables.
- Profile save/load through JSON.
- Persistent GUI layout/settings support.
- Live statistics and statistics CSV export.
- Custom obstacle shapes: rectangle, circle, and click-drawn polygon.
- Per-shape hit counting.
- Classroom mode with grid, legend, lesson notes, and explainable statistics.

## Run from the zip package

Use one of the launchers:

```text
launch_rain_problem.bat
launch_dockable_gui.bat
launch_classic_pygame.bat
run_headless_smoke.bat
run_diagnostics.bat
check_dependencies.bat
```

Main launchers and diagnostics do **not** install dependencies, upgrade pip, create virtual environments, or download anything. They inspect and launch only.

Optional install scripts are deliberately separate:

```text
optional_install_user_dependencies.bat
optional_install_developer_editable.bat
optional_create_venv_for_developers.bat
```

## Developer validation

```bash
set PYTHONPATH=src
python -m compileall src tests tools
python -m pytest
python tools/run_all_audits.py
python -m rain_problem --headless --frames 300
python -m rain_problem --diagnostics
```

## Current identity

```text
Package: 20260516_04_lfo-shapes
Version: 0.5.0
Revision: R05
```

## Dependency policy

Nothing is installed automatically. Primary launchers, diagnostics, tests, and audits inspect/report/launch only unless the user deliberately runs an optional install script.
