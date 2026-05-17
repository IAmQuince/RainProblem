# Known Limitations — R05

- Dockable GUI mode requires PySide6 to already be installed; no launcher installs it automatically.
- Classic mode requires pygame to already be installed; no launcher installs it automatically.
- Custom polygon prediction uses an approximate sampled predictor; actual collision statistics use the more direct collision test.
- Polygon drawing is point-click based. Freehand sketch simplification is intentionally deferred.
- Shape move/rotate/scale editing is minimal in R05; profile JSON can represent these fields for future GUI expansion.
- The project is not yet a frozen executable; packaging into an EXE is an optional later workflow.
