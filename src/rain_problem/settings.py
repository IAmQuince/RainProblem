"""Settings loading, saving, validation, and normalization."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

from .constants import SETTINGS_SCHEMA_VERSION
from .paths import default_settings_path

SettingsDict = Dict[str, Any]

_DEFAULT_SETTINGS: SettingsDict = {
    "schema_version": SETTINGS_SCHEMA_VERSION,
    "profile_name": "og_v5",
    "dependency_policy": {
        "auto_install_allowed": False,
    },
    "automation": {
        "enable_all": True,
        "channels": [],
    },
    "statistics": {
        "freeze_statistics": False,
        "export_include_particles": True,
        "export_include_shapes": True,
    },
    "education": {
        "classroom_mode": False,
        "show_grid": False,
        "show_legend": True,
        "show_formula_panel": True,
        "lesson_notes": "Try changing the target speed, spawn density, and obstacle shapes. Watch how the hit-rate and prediction accuracy respond.",
    },
    "custom_shapes": [],
    "window": {
        "width": 800,
        "height": 600,
        "resizable": True,
        "caption": "Rain Problem - Collision Prediction",
    },
    "simulation": {
        "fps": 60,
        "circle_radius": 5,
        "circle_speed_px_s": 300.0,
        "target_width": 100,
        "target_height": 200,
        "target_speed_px_s": 180.0,
        "spawn_attempts_per_frame": 5,
        "spawn_probability": 0.5,
        "random_seed": None,
        "max_active_circles": 5000,
        "prediction_mode": "continuous_swept_interval",
        "enable_actual_collision_tracking": True,
        "wind_px_s": 0.0,
    },
    "visuals": {
        "background_color": [0, 0, 0],
        "safe_color": [0, 255, 0],
        "predicted_collision_color": [255, 0, 0],
        "target_color": [255, 255, 255],
        "hud_color": [220, 220, 220],
        "overlay_color": [120, 120, 120],
        "help_background_color": [20, 20, 20],
        "show_hud": True,
        "show_help": False,
        "show_prediction_overlay": False,
        "overlay_alpha": 0.45,
        "custom_shape_color": [90, 160, 255],
        "false_negative_color": [255, 180, 0],
        "actual_collision_outline_color": [255, 255, 255],
    },
    "runtime": {
        "autosave_settings": False,
        "diagnostics_on_startup": False,
        "last_settings_path": None,
    },
    "ui": {
        "frontend": "auto",
        "theme": "system",
        "ui_scale": 1.0,
        "autosave_layout": True,
        "restore_last_session": True,
        "classroom_mode": False,
    },
}


def default_settings() -> SettingsDict:
    """Return a deep copy of built-in defaults."""
    return copy.deepcopy(_DEFAULT_SETTINGS)


def deep_merge(base: SettingsDict, override: Mapping[str, Any]) -> SettingsDict:
    """Recursively merge override into base and return base."""
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(base.get(key), dict):
            deep_merge(base[key], value)  # type: ignore[index]
        else:
            base[key] = copy.deepcopy(value)
    return base


def load_settings(path: Optional[str | Path] = None) -> SettingsDict:
    """Load settings from JSON, merged over built-in defaults.

    If *path* is omitted and config/default_settings.json exists, that file
    is used. If the file is absent, built-in defaults are returned.
    """
    settings = default_settings()
    candidate = default_settings_path() if path is None else Path(path)
    if candidate.exists():
        with candidate.open("r", encoding="utf-8") as f:
            loaded = json.load(f)
        if not isinstance(loaded, dict):
            raise ValueError(f"Settings file must contain a JSON object: {candidate}")
        deep_merge(settings, loaded)
    normalize_settings(settings)
    return settings


def save_settings(settings: Mapping[str, Any], path: str | Path) -> None:
    """Write settings to JSON."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, sort_keys=True)
        f.write("\n")


def normalize_settings(settings: SettingsDict) -> None:
    """Validate and normalize key setting values in-place."""
    win = settings.setdefault("window", {})
    sim = settings.setdefault("simulation", {})
    vis = settings.setdefault("visuals", {})
    runtime = settings.setdefault("runtime", {})
    dependency_policy = settings.setdefault("dependency_policy", {})
    ui = settings.setdefault("ui", {})
    automation = settings.setdefault("automation", {})
    statistics = settings.setdefault("statistics", {})
    education = settings.setdefault("education", {})

    win["width"] = max(320, int(win.get("width", 800)))
    win["height"] = max(240, int(win.get("height", 600)))
    win["resizable"] = bool(win.get("resizable", True))
    win["caption"] = str(win.get("caption", "Rain Problem"))

    sim["fps"] = max(1, int(sim.get("fps", 60)))
    sim["circle_radius"] = max(1, int(sim.get("circle_radius", 5)))
    sim["circle_speed_px_s"] = max(0.0, float(sim.get("circle_speed_px_s", 300.0)))
    sim["target_width"] = max(1, int(sim.get("target_width", 100)))
    sim["target_height"] = max(1, int(sim.get("target_height", 200)))
    sim["target_speed_px_s"] = float(sim.get("target_speed_px_s", 180.0))
    sim["spawn_attempts_per_frame"] = max(0, int(sim.get("spawn_attempts_per_frame", 5)))
    sim["spawn_probability"] = min(1.0, max(0.0, float(sim.get("spawn_probability", 0.5))))
    sim["max_active_circles"] = max(1, int(sim.get("max_active_circles", 5000)))
    sim["prediction_mode"] = str(sim.get("prediction_mode", "continuous_swept_interval"))
    sim["enable_actual_collision_tracking"] = bool(sim.get("enable_actual_collision_tracking", False))
    sim["wind_px_s"] = float(sim.get("wind_px_s", 0.0))

    for key, default in {
        "background_color": [0, 0, 0],
        "safe_color": [0, 255, 0],
        "predicted_collision_color": [255, 0, 0],
        "target_color": [255, 255, 255],
        "hud_color": [220, 220, 220],
        "overlay_color": [120, 120, 120],
        "help_background_color": [20, 20, 20],
        "false_negative_color": [255, 180, 0],
        "actual_collision_outline_color": [255, 255, 255],
        "custom_shape_color": [90, 160, 255],
    }.items():
        vis[key] = normalize_color(vis.get(key, default), default)

    vis["show_hud"] = bool(vis.get("show_hud", True))
    vis["show_help"] = bool(vis.get("show_help", False))
    vis["show_prediction_overlay"] = bool(vis.get("show_prediction_overlay", False))
    vis["overlay_alpha"] = min(1.0, max(0.0, float(vis.get("overlay_alpha", 0.45))))
    dependency_policy["auto_install_allowed"] = False

    automation["enable_all"] = bool(automation.get("enable_all", True))
    if not isinstance(automation.get("channels", []), list):
        automation["channels"] = []

    statistics["freeze_statistics"] = bool(statistics.get("freeze_statistics", False))
    statistics["export_include_particles"] = bool(statistics.get("export_include_particles", True))
    statistics["export_include_shapes"] = bool(statistics.get("export_include_shapes", True))

    education["classroom_mode"] = bool(education.get("classroom_mode", False))
    education["show_grid"] = bool(education.get("show_grid", False))
    education["show_legend"] = bool(education.get("show_legend", True))
    education["show_formula_panel"] = bool(education.get("show_formula_panel", True))
    education["lesson_notes"] = str(education.get("lesson_notes", ""))

    if not isinstance(settings.get("custom_shapes", []), list):
        settings["custom_shapes"] = []

    runtime["autosave_settings"] = bool(runtime.get("autosave_settings", False))
    runtime["diagnostics_on_startup"] = bool(runtime.get("diagnostics_on_startup", False))
    if runtime.get("last_settings_path") is not None:
        runtime["last_settings_path"] = str(runtime.get("last_settings_path"))

    allowed_modes = {"og_spawn_snapshot", "top_or_bottom", "swept_interval", "continuous_swept_interval", "sampled_custom_shape_prediction"}
    if sim["prediction_mode"] not in allowed_modes:
        sim["prediction_mode"] = "continuous_swept_interval"

    ui["frontend"] = str(ui.get("frontend", "qt"))
    if ui["frontend"] not in {"qt", "pygame", "auto"}:
        ui["frontend"] = "auto"
    ui["theme"] = str(ui.get("theme", "system"))
    if ui["theme"] not in {"system", "dark", "light"}:
        ui["theme"] = "system"
    ui["ui_scale"] = min(2.5, max(0.5, float(ui.get("ui_scale", 1.0))))
    ui["autosave_layout"] = bool(ui.get("autosave_layout", True))
    ui["restore_last_session"] = bool(ui.get("restore_last_session", True))
    ui["classroom_mode"] = bool(ui.get("classroom_mode", education.get("classroom_mode", False)))


def normalize_color(value: Any, default: list[int] | None = None) -> list[int]:
    """Return a safe RGB list from arbitrary list-like input."""
    if default is None:
        default = [255, 255, 255]
    if not isinstance(value, (list, tuple)) or len(value) < 3:
        return list(default)
    return [
        min(255, max(0, int(value[0]))),
        min(255, max(0, int(value[1]))),
        min(255, max(0, int(value[2]))),
    ]
