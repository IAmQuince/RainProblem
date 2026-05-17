from __future__ import annotations

from pathlib import Path

from rain_problem.automation import AutomationChannel
from rain_problem.model import CircleState
from rain_problem.profiles import load_profile, save_profile
from rain_problem.settings import default_settings
from rain_problem.shape_collision import circle_intersects_polygon, circle_intersects_shape
from rain_problem.shapes import CustomShape, shapes_from_settings
from rain_problem.simulation import RainSimulation
from rain_problem.statistics import export_statistics_csv, summary_metrics


def test_profile_roundtrip_preserves_automation_and_polygon(tmp_path: Path) -> None:
    settings = default_settings()
    settings["automation"]["channels"] = [AutomationChannel(id="a1", label="A1", target_path="simulation.target_speed_px_s", enabled=True).to_dict()]
    settings["custom_shapes"] = [CustomShape(id="poly", label="Poly", kind="polygon", points=[(0, 0), (10, 0), (10, 10)]).to_dict()]
    path = tmp_path / "profile.json"
    save_profile(settings, path, name="roundtrip")
    loaded = load_profile(path)
    assert loaded["automation"]["channels"][0]["id"] == "a1"
    assert loaded["custom_shapes"][0]["id"] == "poly"


def test_circle_polygon_collision_edge_inside_and_miss() -> None:
    points = [(0, 0), (100, 0), (100, 100), (0, 100)]
    assert circle_intersects_polygon(50, 50, 5, points)
    assert circle_intersects_polygon(102, 50, 3, points)
    assert not circle_intersects_polygon(150, 150, 5, points)


def test_circle_intersects_custom_shape() -> None:
    shape = CustomShape(id="c", label="Circle", kind="circle", x=50, y=50, radius=10)
    circle = CircleState(x=60, y=50, radius=5, speed_px_s=100)
    assert circle_intersects_shape(circle, shape)


def test_per_shape_hit_counts_increment_once() -> None:
    settings = default_settings()
    settings["simulation"]["spawn_attempts_per_frame"] = 0
    settings["custom_shapes"] = [CustomShape(id="box", label="Box", kind="rectangle", x=10, y=10, width=100, height=100).to_dict()]
    sim = RainSimulation(settings)
    sim.state.circles.append(CircleState(x=50, y=50, radius=5, speed_px_s=100))
    sim.update_actual_collision_tracking(0.1)
    sim.update_actual_collision_tracking(0.1)
    assert sim.state.stats.per_shape_stats["box"]["actual_hits"] == 1
    assert sim.state.stats.actual_collisions == 1


def test_statistics_summary_and_csv_export(tmp_path: Path) -> None:
    metrics = summary_metrics({"spawned": 4, "actual_collisions": 1, "false_positive_candidates": 0, "false_negative_candidates": 0})
    assert metrics["hit_rate_percent"] == 25.0
    out = tmp_path / "stats.csv"
    export_statistics_csv(out, {"spawned": 4, "actual_collisions": 1, "per_shape_stats": {"s": {"label": "S", "actual_hits": 2}}})
    assert "hit_rate_percent" in out.read_text(encoding="utf-8")
