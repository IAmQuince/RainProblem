# Product Requirements

**Document ID:** RP-REQ-R03  
**Revision:** R03

## Purpose

Rain Problem shall preserve the original collision-prediction simulation while evolving into a documented, testable, extensible educational simulation package with a dockable GUI and corrected moving-target prediction.

## Requirements

- REQ-PKG-001: Preserve the OG source as a frozen baseline.
- REQ-PKG-002: Provide an importable Python package.
- REQ-PKG-003: Provide GitHub-ready project metadata.
- REQ-PKG-004: Provide seed-inspired governance, support, security, and CI files.
- REQ-SIM-001: Preserve OG visual identity and a classic Pygame frontend.
- REQ-SIM-002: Support headless simulation.
- REQ-PRED-001: Predict particle/target collision at spawn time.
- REQ-PRED-002: Handle target wraparound interval cases.
- REQ-PRED-003: Correctly predict moving-front-face collisions using swept relative motion.
- REQ-PRED-004: Retain legacy endpoint prediction for comparison.
- REQ-SET-001: Load and save JSON settings.
- REQ-DIAG-001: Generate diagnostic reports.
- REQ-UI-001: Provide basic interactive controls.
- REQ-UI-002: Provide a dockable Qt GUI with Inputs, Results, Scenario, and Logs panels.
- REQ-UI-003: Persist GUI layout, theme, and UI scale using QSettings.
- REQ-LAUNCH-001: Provide a double-click Windows launcher that bootstraps a local environment.
- REQ-EXP-001: Export PNG screenshots.
- REQ-EXP-002: Export CSV state snapshots.
