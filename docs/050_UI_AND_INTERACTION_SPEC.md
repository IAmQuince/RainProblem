# UI and Interaction Specification

## Frontends

Rain Problem now supports two graphical frontends:

- `qt`: dockable PySide6 studio frontend.
- `pygame`: classic Pygame frontend.

`auto` tries Qt first and falls back to Pygame.

## Dockable GUI panels

- Inputs: simulation and prediction controls.
- Results: live counters and metrics.
- Scenario: reset/load/save/export/diagnostics actions.
- Logs: runtime event log.

## Menus

- File: open/save settings, export CSV, export PNG, diagnostics, exit.
- Simulation: pause/reset/overlay/help/defaults.
- View: dock toggles and restore layout.
- Settings: theme, UI scale, autosave layout.
- Help: about.

## Keyboard controls

- Space: pause/resume.
- R: reset.
- H/F1: help overlay.
- D: diagnostics.
- S: screenshot.
- P: prediction overlay.
- O: reload defaults.
- Left/Right: target speed.
- +/-: circle speed.
- [/]: spawn attempts.
- Esc: close.
