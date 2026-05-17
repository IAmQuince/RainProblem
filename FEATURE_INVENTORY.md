# Feature Inventory — Rain Problem R05

## Preserved baseline feature IDs

- FEAT-OG-001: Pygame startup and window creation.
- FEAT-OG-002: Fixed 800x600 black simulation canvas.
- FEAT-OG-003: Falling green particles.
- FEAT-OG-004: Red predicted-collision particles.
- FEAT-OG-005: White moving rectangle target.
- FEAT-OG-006: Constant downward circle speed.
- FEAT-OG-007: Constant rightward rectangle speed with wraparound.
- FEAT-OG-008: Per-spawn collision prediction.
- FEAT-OG-009: Circle cleanup after leaving screen.
- FEAT-OG-010: Window close exits simulation.

## Preserved R03/R05 features

- FEAT-PRED-011: Swept relative-motion prediction catches moving front-face collisions.
- FEAT-GUI-001: Optional dockable GUI frontend.
- FEAT-LAUNCH-001: Windows source-tree launcher.
- FEAT-LAUNCH-002: Launcher failure log and diagnostics path.
- FEAT-DIAG-002: Internal import and required-symbol diagnostic probes.

## R05 features

- FEAT-AUTO-001: LFO automation channels for simulation variables.
- FEAT-AUTO-002: Per-channel enabled flag.
- FEAT-AUTO-003: Waveforms: sine, triangle, square, saw, pulse, sample-hold noise, random walk, constant offset.
- FEAT-AUTO-004: Automation applies to effective runtime settings without mutating saved base settings.
- FEAT-PROF-001: Profile JSON save/load helpers.
- FEAT-PROF-002: Last-session/profile persistence hook.
- FEAT-STAT-001: Live hit-rate and prediction statistics.
- FEAT-STAT-002: Per-shape hit tracking.
- FEAT-STAT-003: Statistics CSV export.
- FEAT-SHAPE-001: Rectangle/circle/polygon custom obstacle shapes.
- FEAT-SHAPE-002: Click-to-add polygon drawing in the Qt canvas.
- FEAT-SHAPE-003: Circle-vs-polygon collision detection.
- FEAT-EDU-001: Classroom mode grid, legend, lesson notes, and statistic explanation hooks.
