"""Compatibility shims for early Rain Problem package revisions."""

from __future__ import annotations

from .app import run_app, run_headless
from .prediction import predict_circle_target_collision
from .settings import default_settings, load_settings, save_settings
from .simulation import RainSimulation, run_headless_simulation

__all__ = [
    "RainSimulation",
    "default_settings",
    "load_settings",
    "predict_circle_target_collision",
    "run_app",
    "run_headless",
    "run_headless_simulation",
    "save_settings",
]
