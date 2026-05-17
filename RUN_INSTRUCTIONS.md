# Run Instructions — Rain Problem R05

## Windows zip workflow

Double-click one of:

```text
launch_rain_problem.bat
launch_dockable_gui.bat
launch_classic_pygame.bat
```

These scripts do not install anything, do not create a virtual environment, and do not upgrade pip.

## Diagnostics

```text
run_diagnostics.bat
check_dependencies.bat
run_headless_smoke.bat
```

## Optional dependencies

To run the dockable GUI, PySide6 must already be available.  To run the classic Pygame frontend, pygame must already be available.

To install optional dependencies, deliberately run `optional_install_user_dependencies.bat` or install them manually. Main launchers never call optional installers.
