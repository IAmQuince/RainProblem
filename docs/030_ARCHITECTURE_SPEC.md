# Architecture Spec

**Document ID:** RP-ARCH-R03  
**Revision:** R03

Rain Problem separates package startup, settings, model state, prediction math, simulation stepping, rendering, input, GUI frontends, and diagnostics.

## Layers

1. Core model: `model.py`
2. Prediction math: `prediction.py`
3. Simulation stepping: `simulation.py`
4. Settings/persistence: `settings.py`
5. Classic frontend: `rendering.py`, `input.py`, Pygame loop in `app.py`
6. Dockable frontend: `qt_gui.py`
7. Diagnostics and tools: `diagnostics.py`, `tools/`

## Frontend rule

The simulation core must not import PySide6 or Pygame.  GUI dependencies remain optional so headless tests and package audits can run in simple environments.

## Prediction rule

The default predictor is `swept_interval`.  Legacy endpoint behavior is retained under `top_or_bottom` for comparison and regression investigation.
