# GUI Development Platform and Design Guide

## Current decision

Use PySide6 for the full dockable GUI and keep Pygame as the classic visualization frontend.

## Reason

Pygame is good for quick simulation drawing, but dockable panels, persistent layout, menus, forms, and export workflows are more naturally handled by Qt.

## GUI design baseline

- QMainWindow central canvas.
- QDockWidget panels for Inputs, Results, Scenario, and Logs.
- QSettings for layout/theme/UI scale.
- File menu for JSON settings, CSV export, PNG export, and diagnostics.
- Display-independent simulation core.

## Future direction

Add a selected-particle inspector, scenario browser, replay dock, and richer visual explanation overlay.
