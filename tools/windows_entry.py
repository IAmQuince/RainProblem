"""PyInstaller entry point for the dockable Rain Problem GUI."""

from rain_problem.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main(["--gui", "qt"]))
