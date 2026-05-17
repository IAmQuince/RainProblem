# Acceptance Test Plan

## Automated

1. `python -m compileall src tests tools`
2. `PYTHONPATH=src python -m pytest`
3. `PYTHONPATH=src python tools/structure_audit.py`
4. `PYTHONPATH=src python tools/dependency_audit.py`
5. `PYTHONPATH=src python tools/feature_inventory_check.py`
6. `PYTHONPATH=src python tools/run_headless_smoke.py --frames 300`
7. `PYTHONPATH=src python -m rain_problem --diagnostics`

## Manual Windows GUI

1. Double-click `launch_rain_problem.bat`.
2. Confirm the dockable GUI opens.
3. Confirm Inputs, Results, Scenario, and Logs panels can be moved/docked.
4. Confirm particles near the moving front face that will hit are red under `swept_interval` mode.
5. Switch prediction mode to `top_or_bottom` and confirm legacy behavior is available for comparison.
6. Export PNG screenshot.
7. Export CSV snapshot.
8. Close and reopen; confirm layout restoration.

## Manual Classic Pygame

1. Double-click `launch_classic_pygame.bat`.
2. Confirm classic display starts.
3. Confirm `P`, `H`, `R`, `S`, `D`, and `Esc` work.

## R05 Acceptance Tests

- TEST-LAUNCH-004: `python tools/launcher_policy_audit.py` must pass and primary launchers must contain no forbidden install/venv commands.
- TEST-PRED-013: active drops are refreshed after target motion before visible drawing.
- TEST-DIAG-004: diagnostics include launcher policy and package path sections.


## R05 Acceptance Tests

- TEST-AUTO-001: `tests/test_automation_waveforms.py` verifies per-channel enable/disable model and channel application.
- TEST-AUTO-002: `tests/test_automation_waveforms.py` verifies waveform outputs.
- TEST-AUTO-003: automation application must not mutate saved base settings.
- TEST-PROF-001: `tests/test_profiles_shapes_statistics.py` verifies profile JSON round-trip.
- TEST-STAT-001: live statistics and per-shape statistics are exercised by simulation tests.
- TEST-STAT-002: statistics CSV export is verified.
- TEST-SHAPE-001: custom rectangle/circle/polygon shape objects are serializable.
- TEST-SHAPE-002: circle-vs-polygon collision tests pass.
- TEST-SHAPE-003: custom shape profile persistence tests pass.
- TEST-EDU-001: classroom mode settings normalize and GUI exposes lesson notes/grid/legend controls.
- TEST-LAUNCH-005: launcher policy audit still passes after R05 changes.
