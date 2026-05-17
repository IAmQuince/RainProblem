"""Diagnostic report generation.

R05 expands diagnostics with automation/profile/statistics/custom-shape probes while preserving the no-auto-install launcher policy.  The R02 report showed
PySide6 and Pygame availability but missed an internal Qt import failure caused
by a missing ``runtime_dir`` export in ``rain_problem.paths``.  This module now
checks internal import symbols and GUI importability when dependencies are
present.
"""

from __future__ import annotations

import importlib
import importlib.util
import json
import platform
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import get_app_info
from .paths import default_settings_path, package_root, reports_dir
from .settings import load_settings
from .simulation import run_headless_simulation


def dependency_status(module_name: str, version_attr: str | None = None) -> dict:
    """Return dependency availability without forcing graphical startup."""
    found = importlib.util.find_spec(module_name) is not None
    result = {"available": found, "version": None, "import_error": None}
    if found:
        try:
            module = __import__(module_name)
            if version_attr and hasattr(module, version_attr):
                value = getattr(module, version_attr)
                result["version"] = getattr(value, "ver", value)
            else:
                result["version"] = getattr(module, "__version__", None)
        except Exception as exc:  # pragma: no cover - environment-specific
            result["import_error"] = f"{type(exc).__name__}: {exc}"
    return result


def import_probe(module_name: str, attributes: list[str] | None = None) -> dict:
    """Import a module and optionally verify expected attributes."""
    result = {
        "module": module_name,
        "status": "PASS",
        "missing_attributes": [],
        "error": None,
    }
    try:
        module = importlib.import_module(module_name)
        for attr in attributes or []:
            if not hasattr(module, attr):
                result["missing_attributes"].append(attr)
        if result["missing_attributes"]:
            result["status"] = "FAIL"
    except Exception as exc:
        result["status"] = "FAIL"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
    return result


def pygame_status() -> dict:
    """Return Pygame availability without requiring graphical startup."""
    return dependency_status("pygame", "version")


def pyside6_status() -> dict:
    """Return PySide6 availability without creating a QApplication."""
    status = dependency_status("PySide6")
    qtwidgets = import_probe("PySide6.QtWidgets") if status["available"] else {"status": "SKIP", "reason": "PySide6 unavailable"}
    status["QtWidgets_probe"] = qtwidgets
    return status


def internal_import_status() -> dict:
    """Return package internal import probes that must pass before GUI launch."""
    probes = [
        import_probe("rain_problem.paths", ["runtime_dir", "runtime_data_dir", "screenshots_dir", "reports_dir"]),
        import_probe("rain_problem.settings", ["load_settings", "save_settings", "normalize_settings"]),
        import_probe("rain_problem.prediction", ["predict_circle_target_collision_result"]),
        import_probe("rain_problem.simulation", ["RainSimulation", "run_headless_simulation"]),
        import_probe("rain_problem.automation", ["AutomationChannel", "apply_automation", "waveform_unit_value"]),
        import_probe("rain_problem.profiles", ["save_profile", "load_profile", "autosave_last_session"]),
        import_probe("rain_problem.statistics", ["export_statistics_csv", "explain_statistic"]),
        import_probe("rain_problem.shapes", ["CustomShape", "shapes_from_settings"]),
        import_probe("rain_problem.shape_collision", ["circle_intersects_shape", "circle_intersects_polygon"]),
    ]
    return {"status": "PASS" if all(p["status"] == "PASS" for p in probes) else "FAIL", "probes": probes}


def gui_import_status() -> dict:
    """Return Qt GUI import status without creating the QApplication."""
    if importlib.util.find_spec("PySide6") is None:
        return {"status": "SKIP", "reason": "PySide6 not installed"}
    return import_probe("rain_problem.qt_gui", ["run_qt_app", "RainMainWindow", "RainCanvas"])


def launcher_policy_status() -> dict:
    """Inspect launcher scripts for forbidden automatic install/environment actions."""
    root = package_root()
    forbidden = [
        "pip install",
        "pip download",
        "pip wheel",
        "--upgrade pip",
        "-m venv",
        "virtualenv",
        ".venv\\Scripts\\activate",
        ".venv/Scripts/activate",
    ]
    main_scripts = [
        "launch_rain_problem.bat",
        "launch_classic_pygame.bat",
        "launch_dockable_gui.bat",
        "run_diagnostics.bat",
        "run_headless_smoke.bat",
        "run_tests.bat",
        "run_full_validation.bat",
        "check_dependencies.bat",
        "build_windows_app.bat",
    ]
    hits: list[dict] = []
    for rel in main_scripts:
        path = root / rel
        if not path.exists():
            hits.append({"script": rel, "issue": "missing"})
            continue
        text = path.read_text(encoding="utf-8", errors="ignore").lower()
        for needle in forbidden:
            if needle.lower() in text:
                hits.append({"script": rel, "issue": "forbidden_pattern", "pattern": needle})
    return {
        "status": "PASS" if not hits else "FAIL",
        "policy": "main launchers and diagnostics inspect/report/launch only; optional_install_* scripts are user-initiated",
        "hits": hits,
    }


def package_path_status() -> dict:
    """Report path shape issues that can affect Windows users."""
    root = package_root()
    parent_same_name = root.parent.name == root.name
    max_path = max((len(str(path)) for path in root.rglob("*") if path.exists()), default=len(str(root)))
    return {
        "package_root": str(root),
        "parent_folder": str(root.parent),
        "double_nested_same_name": parent_same_name,
        "max_observed_path_length": max_path,
        "path_length_warning": max_path > 220,
    }


def feature_probe_status(settings: dict) -> dict:
    """Run deterministic R05 automation/profile/shape/statistics probes."""
    import tempfile
    from .automation import AutomationChannel, apply_automation
    from .model import CircleState
    from .profiles import load_profile, save_profile
    from .shape_collision import circle_intersects_shape
    from .shapes import CustomShape
    from .statistics import summary_metrics

    ch = AutomationChannel(id="probe", label="Probe", target_path="simulation.target_speed_px_s", enabled=True, waveform="sine", base_value=100.0, amplitude=50.0, frequency_hz=0.25, phase_deg=90.0, min_value=0.0, max_value=200.0)
    effective = apply_automation(settings, 0.0, [ch])
    automation_ok = abs(float(effective["simulation"]["target_speed_px_s"]) - 150.0) < 1e-6

    shape = CustomShape(id="shape_probe", label="Shape Probe", kind="polygon", points=[(0, 0), (100, 0), (100, 100), (0, 100)])
    shape_ok = circle_intersects_shape(CircleState(x=50, y=50, radius=5, speed_px_s=100), shape)

    metrics = summary_metrics({"spawned": 10, "actual_collisions": 3, "false_positive_candidates": 1, "false_negative_candidates": 1})
    stats_ok = abs(metrics["hit_rate_percent"] - 30.0) < 1e-6

    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "probe.profile.json"
        probe_settings = dict(settings)
        probe_settings["automation"] = {"enable_all": True, "channels": [ch.to_dict()]}
        save_profile(probe_settings, path, name="probe")
        loaded = load_profile(path)
        profile_ok = bool(loaded.get("automation", {}).get("channels"))

    ok = automation_ok and shape_ok and stats_ok and profile_ok
    return {
        "status": "PASS" if ok else "FAIL",
        "automation_probe": automation_ok,
        "shape_collision_probe": shape_ok,
        "statistics_probe": stats_ok,
        "profile_roundtrip_probe": profile_ok,
    }


def prediction_probe_status(settings: dict) -> dict:
    """Run deterministic front-face and continuous-refresh checks."""
    from .model import CircleState, TargetState
    from .prediction import predict_circle_target_collision_legacy, predict_circle_target_collision_result
    from .simulation import RainSimulation

    circle = CircleState(x=650, y=0, radius=5, speed_px_s=300)
    target = TargetState(x=300, y=400, width=100, height=200, speed_px_s=180)
    legacy = predict_circle_target_collision_legacy(circle, target, 600, 800)
    swept = predict_circle_target_collision_result(circle, target, 600, 800, mode="swept_interval")

    sim_settings = json.loads(json.dumps(settings))
    sim_settings["window"]["width"] = 800
    sim_settings["window"]["height"] = 600
    sim_settings["simulation"]["random_seed"] = 1
    sim_settings["simulation"]["spawn_attempts_per_frame"] = 0
    sim = RainSimulation(sim_settings)
    moving_circle = CircleState(x=650, y=150, radius=5, speed_px_s=300)
    sim.state.circles.append(moving_circle)
    before = moving_circle.predicted_collision
    sim.refresh_predictions()
    after = moving_circle.predicted_collision

    ok = (legacy is False) and swept.will_collide and after
    return {
        "status": "PASS" if ok else "FAIL",
        "legacy_front_face_case": legacy,
        "swept_front_face_case": swept.will_collide,
        "swept_reason": swept.reason,
        "continuous_refresh_before": before,
        "continuous_refresh_after": after,
    }


def generate_diagnostic_report(settings_path: Optional[str | Path] = None) -> Path:
    """Write a copy/pasteable diagnostic report and return its path."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = reports_dir() / f"diagnostic_report_{stamp}.txt"
    lines: list[str] = []
    lines.append("Rain Problem Diagnostic Report")
    lines.append("================================")
    lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append("")
    lines.append("[App]")
    for key, value in get_app_info().items():
        lines.append(f"{key}: {value}")
    lines.append("")
    lines.append("[Python]")
    lines.append(f"executable: {sys.executable}")
    lines.append(f"version: {sys.version.replace(chr(10), ' ')}")
    lines.append(f"platform: {platform.platform()}")
    lines.append(f"cwd: {Path.cwd()}")
    lines.append(f"package_root: {package_root()}")
    lines.append("")
    lines.append("[Settings]")
    resolved_settings_path = Path(settings_path) if settings_path else default_settings_path()
    lines.append(f"requested_settings_path: {resolved_settings_path}")
    try:
        settings = load_settings(settings_path)
        lines.append("settings_load: PASS")
        lines.append(json.dumps(settings, indent=2, sort_keys=True))
    except Exception:
        settings = None
        lines.append("settings_load: FAIL")
        lines.append(traceback.format_exc())
    lines.append("")
    lines.append("[PySide6]")
    lines.append(json.dumps(pyside6_status(), indent=2, sort_keys=True))
    lines.append("")
    lines.append("[Pygame]")
    lines.append(json.dumps(pygame_status(), indent=2, sort_keys=True))
    lines.append("")
    lines.append("[Internal Imports]")
    lines.append(json.dumps(internal_import_status(), indent=2, sort_keys=True))
    lines.append("")
    lines.append("[Launcher Policy]")
    lines.append(json.dumps(launcher_policy_status(), indent=2, sort_keys=True))
    lines.append("")
    lines.append("[Package Path]")
    lines.append(json.dumps(package_path_status(), indent=2, sort_keys=True))
    lines.append("")
    lines.append("[Qt GUI Import]")
    lines.append(json.dumps(gui_import_status(), indent=2, sort_keys=True))
    lines.append("")
    lines.append("[Prediction Probes]")
    try:
        probe_settings = settings or load_settings()
        lines.append(json.dumps(prediction_probe_status(probe_settings), indent=2, sort_keys=True))
    except Exception:
        lines.append("prediction_probes: FAIL")
        lines.append(traceback.format_exc())
    lines.append("")
    lines.append("[R05 Feature Probes]")
    try:
        feature_settings = settings or load_settings()
        lines.append(json.dumps(feature_probe_status(feature_settings), indent=2, sort_keys=True))
    except Exception:
        lines.append("feature_probes: FAIL")
        lines.append(traceback.format_exc())
    lines.append("")
    lines.append("[Headless Smoke]")
    try:
        summary = run_headless_simulation(settings or load_settings(), frames=60)
        lines.append("headless_smoke: PASS")
        lines.append(json.dumps(summary, indent=2, sort_keys=True))
    except Exception:
        lines.append("headless_smoke: FAIL")
        lines.append(traceback.format_exc())
    lines.append("")
    lines.append("[Summary]")
    lines.append("Copy this whole file into the support conversation if graphical startup, prediction behavior, or package structure fails.")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
