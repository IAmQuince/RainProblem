# Package Manifest — Rain Problem R05

Package: `20260516_04_lfo-shapes`  
Version: 0.5.0  
Revision: R05

## Entry points

- `launch_rain_problem.bat` — inspect/launch only, auto-selects available frontend.
- `launch_dockable_gui.bat` — inspect/launch only, PySide6 required if already installed.
- `launch_classic_pygame.bat` — inspect/launch only, pygame required if already installed.
- `run_diagnostics.bat` — inspection only.
- `run_headless_smoke.bat` — pure-Python headless smoke.
- `check_dependencies.bat` — dependency inspection only.

## Optional install scripts

These are separate and user-initiated only:

- `optional_install_user_dependencies.bat`
- `optional_install_developer_editable.bat`
- `optional_create_venv_for_developers.bat`

## Main code modules

- `automation.py` — LFO channels and waveform evaluation.
- `profiles.py` — profile save/load.
- `statistics.py` — statistics summary and CSV export.
- `shapes.py` — custom obstacle shape definitions.
- `shape_collision.py` — custom shape collision tests.
- `simulation.py` — headless simulation and integration.
- `qt_gui.py` — optional dockable GUI frontend.
- `rendering.py` — optional Pygame frontend rendering.

## Tests

- `tests/test_automation_waveforms.py`
- `tests/test_profiles_shapes_statistics.py`
- Existing import, launcher, prediction, settings, and smoke tests.
