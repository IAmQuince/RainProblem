"""Rain Problem package.

A collision-prediction rain prototype formalized into a testable,
documented, GitHub-ready package with headless simulation, Pygame classic
mode, and a dockable PySide6 studio GUI.
"""

from __future__ import annotations

from .constants import APP_NAME, PACKAGE_ID, REVISION, __version__

__all__ = ["APP_NAME", "PACKAGE_ID", "REVISION", "__version__", "get_app_info"]


def get_app_info() -> dict:
    """Return package identity information."""
    return {
        "app_name": APP_NAME,
        "package_id": PACKAGE_ID,
        "revision": REVISION,
        "version": __version__,
    }
