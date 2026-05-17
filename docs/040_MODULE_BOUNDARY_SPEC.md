# Module Boundary Spec

**Document ID:** RP-MODULES-R03  
**Revision:** R03

| Module | Owns | Must not own |
|---|---|---|
| `constants.py` | package identity | mutable settings |
| `settings.py` | defaults, JSON load/save, normalization | rendering |
| `model.py` | dataclasses/state | GUI imports |
| `prediction.py` | collision prediction math | event loops |
| `simulation.py` | spawning, stepping, cleanup, metrics | drawing APIs |
| `rendering.py` | Pygame drawing | simulation rules |
| `input.py` | Pygame event handling | prediction math |
| `qt_gui.py` | PySide6 dockable frontend | core simulation ownership |
| `diagnostics.py` | environment and smoke reports | user interaction |
| `app.py` | frontend routing | low-level geometry math |
