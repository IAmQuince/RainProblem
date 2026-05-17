"""Path helpers for Rain Problem.

Revision R03 adds compatibility aliases used by the GUI and diagnostics.  The
R02 launcher failure was caused by ``qt_gui`` importing ``runtime_dir`` while
this module only exposed ``runtime_data_dir``.
"""

from __future__ import annotations

from pathlib import Path


def package_root() -> Path:
    """Return repository/package root when running from the source tree."""
    return Path(__file__).resolve().parents[2]


def config_dir() -> Path:
    return package_root() / "config"


def default_settings_path() -> Path:
    return config_dir() / "default_settings.json"


def runtime_data_dir() -> Path:
    path = package_root() / "runtime_data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def runtime_dir() -> Path:
    """Compatibility alias for the runtime data directory.

    Kept as a public helper because the Qt GUI and older support scripts refer
    to this name.
    """
    return runtime_data_dir()


def reports_dir() -> Path:
    path = package_root() / "reports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def logs_dir() -> Path:
    path = runtime_data_dir() / "logs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def exports_dir() -> Path:
    path = runtime_data_dir() / "exports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def screenshots_dir() -> Path:
    path = package_root() / "screenshots"
    path.mkdir(parents=True, exist_ok=True)
    return path


def runtime_settings_dir() -> Path:
    path = runtime_data_dir() / "settings"
    path.mkdir(parents=True, exist_ok=True)
    return path
