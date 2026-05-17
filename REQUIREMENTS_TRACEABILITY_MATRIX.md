# Requirements Traceability Matrix

| Requirement | Description | Implementation | Verification |
|---|---|---|---|
| REQ-PRED-001 | Predict future particle/target collision | `src/rain_problem/prediction.py` | `tests/test_prediction.py` |
| REQ-PRED-002 | Catch moving front-face collision cases | swept interval predictor | `test_swept_interval_catches_moving_front_face_hit_missed_by_legacy` |
| REQ-PRED-003 | Preserve legacy predictor for comparison | `predict_circle_target_collision_legacy` | `test_top_or_bottom_mode_preserves_legacy_behavior` |
| REQ-GUI-001 | Provide dockable main GUI | `src/rain_problem/qt_gui.py` | syntax compile; manual GUI smoke |
| REQ-GUI-002 | Provide Inputs, Results, Scenario, Logs panels | `RainMainWindow._build_docks` | manual GUI smoke |
| REQ-GUI-003 | Persist layout/settings | `QSettings` in `qt_gui.py` | manual GUI smoke |
| REQ-LAUNCH-001 | Double-click Windows launch | `launch_rain_problem.bat` | launcher review/manual run |
| REQ-EXP-001 | Export CSV snapshot | `export_csv` | manual GUI smoke |
| REQ-EXP-002 | Export PNG screenshot | `export_png` | manual GUI smoke |
| REQ-TEST-001 | Headless tests without GUI deps | `tests/`, `tools/run_headless_smoke.py` | pytest/headless smoke |
| REQ-GH-001 | GitHub-ready repo files | `.github/`, `CONTRIBUTING.md`, `SECURITY.md`, `SUPPORT.md` | structure audit |

## R05 Additions

| Requirement | Feature | Verification | Files |
|---|---|---|---|
| REQ-LAUNCH-004 | FEAT-LAUNCH-001/002/003/004 | TEST-LAUNCH-004 | `tools/launcher_policy_audit.py`, `tests/test_launcher_policy.py`, launchers |
| REQ-PRED-013 | FEAT-PRED-013 | TEST-PRED-013 | `src/rain_problem/simulation.py`, `tests/test_prediction.py` |
| REQ-DIAG-004 | FEAT-DIAG-002 | TEST-DIAG-004 | `src/rain_problem/diagnostics.py`, `tools/launcher_policy_audit.py` |



## Catalog Coverage Rows

| Requirement | Feature | Verification | Files |
|---|---|---|---|
| REQ-PKG-001 | FEAT-OG-001..010 | Structure audit | `prototype/frozen_baseline/` |
| REQ-PKG-002 | package import | `tests/test_imports.py` | `src/rain_problem/` |
| REQ-PKG-003 | GitHub metadata | Structure/repo health audit | `.github/`, `pyproject.toml` |
| REQ-PKG-004 | Governance files | Structure/repo health audit | root docs, `docs/`, `tools/` |
| REQ-SIM-001 | FEAT-OG visual identity | Manual classic smoke | `src/rain_problem/rendering.py` |
| REQ-SIM-002 | Headless simulation | Headless smoke | `src/rain_problem/simulation.py` |
| REQ-PRED-004 | FEAT-PRED-012 | `tests/test_prediction.py` | `src/rain_problem/prediction.py` |
| REQ-UI-002 | FEAT-GUI-001..007 | Manual GUI smoke/import probe | `src/rain_problem/qt_gui.py` |
| REQ-PRED-005 | FEAT-PRED-013 | `tests/test_prediction.py` | `src/rain_problem/simulation.py` |
| REQ-DIAG-002 | FEAT-DIAG-001 | Diagnostic report | `src/rain_problem/diagnostics.py` |
| REQ-DIAG-003 | FEAT-DIAG-001 | Qt GUI import probe | `src/rain_problem/diagnostics.py` |
| REQ-LAUNCH-002 | FEAT-LAUNCH-001 | Manual launcher failure path | `launch_rain_problem.bat` |

## R05 Additions

| Requirement | Feature | Verification | Files |
|---|---|---|---|
| REQ-AUTO-001 | LFO automation channels | TEST-AUTO-001 | `src/rain_problem/automation.py`, `src/rain_problem/qt_gui.py` |
| REQ-AUTO-002 | Waveform set | TEST-AUTO-002 | `src/rain_problem/automation.py` |
| REQ-AUTO-003 | Effective runtime settings | TEST-AUTO-003 | `src/rain_problem/automation.py`, `src/rain_problem/simulation.py` |
| REQ-PROF-001 | Profile save/load | TEST-PROF-001 | `src/rain_problem/profiles.py` |
| REQ-STAT-001 | Live and per-shape statistics | TEST-STAT-001 | `src/rain_problem/statistics.py`, `src/rain_problem/model.py` |
| REQ-STAT-002 | Statistics CSV export | TEST-STAT-002 | `src/rain_problem/statistics.py`, GUI export action |
| REQ-SHAPE-001 | Custom obstacle shapes | TEST-SHAPE-001 | `src/rain_problem/shapes.py`, `src/rain_problem/qt_gui.py` |
| REQ-SHAPE-002 | Circle-vs-polygon collision | TEST-SHAPE-002 | `src/rain_problem/shape_collision.py` |
| REQ-SHAPE-003 | Custom shape persistence | TEST-SHAPE-003 | `src/rain_problem/profiles.py`, `src/rain_problem/shapes.py` |
| REQ-EDU-001 | Classroom mode | TEST-EDU-001 | `src/rain_problem/qt_gui.py`, `config/default_settings.json` |
| REQ-LAUNCH-005 | No-auto-install preserved | TEST-LAUNCH-005 | `tools/launcher_policy_audit.py`, launchers |
