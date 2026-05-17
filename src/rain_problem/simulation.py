"""Headless simulation engine for Rain Problem."""

from __future__ import annotations

import copy
import random
from typing import Any, Mapping, Optional

from .automation import apply_automation, channels_from_settings, channels_to_dicts
from .model import CircleState, SimulationState, TargetState
from .prediction import circle_overlaps_target_now, predict_circle_target_collision_result
from .shape_collision import circle_intersects_shape
from .shapes import CustomShape, shapes_from_settings, shapes_to_dicts


class RainSimulation:
    """Stateful Rain Problem simulation.

    R05 adds effective runtime settings.  Saved/base settings remain stable while
    enabled LFO automation produces temporary values for each frame.
    """

    def __init__(self, settings: Mapping[str, Any]):
        self.settings = settings if isinstance(settings, dict) else copy.deepcopy(dict(settings))
        self.effective_settings = copy.deepcopy(dict(self.settings))
        self.automation_channels = channels_from_settings(self.settings)
        self.rng = random.Random(self.settings.get("simulation", {}).get("random_seed"))
        self.state = self._build_initial_state()
        self.time_s = 0.0

    def _build_initial_state(self) -> SimulationState:
        win = self.settings["window"]
        sim = self.settings["simulation"]
        width = int(win["width"])
        height = int(win["height"])
        target_width = float(sim["target_width"])
        target_height = float(sim["target_height"])
        target = TargetState(
            x=width / 2.0 - target_width / 2.0,
            y=height - target_height,
            width=target_width,
            height=target_height,
            speed_px_s=float(sim["target_speed_px_s"]),
        )
        state = SimulationState(width=width, height=height, target=target, custom_shapes=shapes_from_settings(self.settings))
        self._ensure_shape_stats(state)
        return state

    def _sync_settings_from_gui(self) -> None:
        """Refresh custom shapes when GUI/settings changed them directly.

        Automation channels are intentionally not rebuilt every frame because
        sample-hold/noise/random-walk channels carry small runtime state.  GUI
        edits update ``self.automation_channels`` directly and then sync the
        serializable representation back to settings.
        """
        self.state.custom_shapes = shapes_from_settings(self.settings)
        self._ensure_shape_stats(self.state)

    def _update_effective_settings(self) -> None:
        self._sync_settings_from_gui()
        self.effective_settings = apply_automation(self.settings, self.time_s, self.automation_channels)
        sim = self.effective_settings.get("simulation", {})
        self.state.target.speed_px_s = float(sim.get("target_speed_px_s", self.state.target.speed_px_s))
        self.state.target.width = max(1.0, float(sim.get("target_width", self.state.target.width)))
        self.state.target.height = max(1.0, float(sim.get("target_height", self.state.target.height)))
        self.state.target.y = self.state.height - self.state.target.height

    def _sim(self) -> Mapping[str, Any]:
        return self.effective_settings.get("simulation", self.settings.get("simulation", {}))

    def reset(self) -> None:
        """Reset simulation state while preserving base settings and RNG object."""
        self.time_s = 0.0
        self.effective_settings = copy.deepcopy(dict(self.settings))
        self.state = self._build_initial_state()

    def resize(self, width: int, height: int) -> None:
        """Resize the simulation world."""
        width = max(320, int(width))
        height = max(240, int(height))
        self.state.width = width
        self.state.height = height
        self.state.target.y = height - self.state.target.height
        self.state.target.x %= width

    def begin_frame(self, dt_s: float, spawn: bool = True) -> SimulationState:
        """Advance the particle side of a frame before drawing."""
        if self.state.paused:
            return self.state
        dt_s = max(0.0, float(dt_s))
        self.time_s += dt_s
        self.state.stats.elapsed_time_s = self.time_s
        self._update_effective_settings()
        if spawn:
            self.spawn_circles()
        self.move_circles(dt_s)
        self.refresh_predictions()
        self.update_actual_collision_tracking(dt_s)
        self.cleanup_circles()
        return self.state

    def end_frame(self, dt_s: float) -> SimulationState:
        """Advance target and refresh classifications before the next draw."""
        if self.state.paused:
            return self.state
        dt_s = max(0.0, float(dt_s))
        self._update_effective_settings()
        self.move_target(dt_s)
        self.refresh_predictions()
        self.update_actual_collision_tracking(dt_s)
        self.cleanup_circles()
        self.state.stats.frames += 1
        return self.state

    def step(self, dt_s: float, spawn: bool = True) -> SimulationState:
        """Advance one complete visible-state frame."""
        self.begin_frame(dt_s, spawn=spawn)
        self.end_frame(dt_s)
        return self.state

    def spawn_circles(self) -> None:
        sim = self._sim()
        attempts = int(sim.get("spawn_attempts_per_frame", 5))
        probability = float(sim.get("spawn_probability", 0.5))
        max_active = int(sim.get("max_active_circles", 5000))
        if len(self.state.circles) >= max_active:
            return
        for _ in range(attempts):
            if len(self.state.circles) >= max_active:
                break
            if self.rng.random() <= probability:
                circle = CircleState(
                    x=float(self.rng.randint(0, self.state.width)),
                    y=0.0,
                    radius=float(sim.get("circle_radius", 5)),
                    speed_px_s=float(sim.get("circle_speed_px_s", 300.0)),
                )
                prediction = predict_circle_target_collision_result(
                    circle,
                    self.state.target,
                    self.state.height,
                    self.state.width,
                    mode=str(sim.get("prediction_mode", "continuous_swept_interval")),
                )
                circle.predicted_collision = prediction.will_collide
                circle.prediction_reason = prediction.reason
                circle.predicted_impact_time_s = prediction.impact_time_s
                self.state.circles.append(circle)
                self.state.stats.spawned += 1
                if circle.predicted_collision:
                    self.state.stats.predicted_collisions += 1
                else:
                    self.state.stats.predicted_safe += 1

    def move_circles(self, dt_s: float) -> None:
        wind = float(self._sim().get("wind_px_s", 0.0))
        for circle in self.state.circles:
            circle.y += circle.speed_px_s * dt_s
            if wind:
                circle.x = (circle.x + wind * dt_s) % self.state.width

    def refresh_predictions(self) -> None:
        """Continuously refresh active-circle prediction status."""
        sim = self._sim()
        mode = str(sim.get("prediction_mode", "continuous_swept_interval"))
        current_hit = 0
        current_safe = 0
        for circle in self.state.circles:
            prediction = predict_circle_target_collision_result(
                circle,
                self.state.target,
                self.state.height,
                self.state.width,
                mode=mode,
            )
            if not prediction.will_collide and mode == "sampled_custom_shape_prediction":
                prediction = self._predict_custom_shape_sampled(circle)
            circle.predicted_collision = prediction.will_collide
            circle.prediction_reason = prediction.reason
            circle.predicted_impact_time_s = prediction.impact_time_s
            if prediction.will_collide:
                current_hit += 1
            else:
                current_safe += 1
        self.state.stats.current_predicted_collisions = current_hit
        self.state.stats.current_predicted_safe = current_safe

    def _predict_custom_shape_sampled(self, circle: CircleState):
        """Conservative approximate prediction against custom shapes.

        The actual collision layer is exact enough for first-pass classroom use;
        this sampled predictor is clearly labeled approximate.
        """
        from .prediction import PredictionResult

        if circle.speed_px_s <= 0:
            return PredictionResult(False, None, "sampled_custom_shape_safe")
        max_t = max(0.0, (self.state.height - circle.y) / circle.speed_px_s)
        samples = 24
        original_y = circle.y
        for i in range(samples + 1):
            t = max_t * i / samples
            probe = CircleState(x=circle.x, y=original_y + circle.speed_px_s * t, radius=circle.radius, speed_px_s=circle.speed_px_s)
            for shape in self.state.custom_shapes:
                if circle_intersects_shape(probe, shape):
                    sid = getattr(shape, "id", "shape")
                    return PredictionResult(True, t, f"sampled_custom_shape:{sid}")
        return PredictionResult(False, None, "sampled_custom_shape_safe")

    def update_actual_collision_tracking(self, dt_s: float = 0.0) -> None:
        """Optionally compare prediction against actual current overlap and shape hits."""
        if not self._sim().get("enable_actual_collision_tracking", False):
            return
        for circle in self.state.circles:
            target_hit = circle_overlaps_target_now(circle, self.state.target, self.state.width)
            shape_hit = False
            for shape in self.state.custom_shapes:
                sid = getattr(shape, "id", "shape")
                if circle_intersects_shape(circle, shape):
                    shape_hit = True
                    if sid not in circle.hit_shape_ids:
                        circle.hit_shape_ids.add(sid)
                        self._record_shape_hit(shape)
                    self._record_shape_contact_time(sid, dt_s)
            if circle.actual_collision:
                continue
            if target_hit or shape_hit:
                circle.actual_collision = True
                self.state.stats.actual_collisions += 1
                if not circle.predicted_collision:
                    self.state.stats.false_negative_candidates += 1

    def _ensure_shape_stats(self, state: SimulationState) -> None:
        for shape in state.custom_shapes:
            sid = getattr(shape, "id", "shape")
            state.stats.per_shape_stats.setdefault(
                sid,
                {
                    "shape_id": sid,
                    "label": getattr(shape, "label", sid),
                    "actual_hits": 0,
                    "predicted_hits": 0,
                    "last_hit_time_s": None,
                    "cumulative_contact_time_s": 0.0,
                },
            )

    def _record_shape_hit(self, shape: CustomShape) -> None:
        sid = shape.id
        self._ensure_shape_stats(self.state)
        row = self.state.stats.per_shape_stats.setdefault(sid, {"shape_id": sid, "label": shape.label, "actual_hits": 0, "predicted_hits": 0, "last_hit_time_s": None, "cumulative_contact_time_s": 0.0})
        row["label"] = shape.label
        row["actual_hits"] = int(row.get("actual_hits", 0)) + 1
        row["last_hit_time_s"] = round(self.time_s, 3)

    def _record_shape_contact_time(self, shape_id: str, dt_s: float) -> None:
        row = self.state.stats.per_shape_stats.get(shape_id)
        if row is not None:
            row["cumulative_contact_time_s"] = float(row.get("cumulative_contact_time_s", 0.0)) + max(0.0, float(dt_s))

    def cleanup_circles(self) -> None:
        before = len(self.state.circles)
        expired_circles = [circle for circle in self.state.circles if circle.y > self.state.height]
        self.state.circles = [circle for circle in self.state.circles if circle.y <= self.state.height]
        for circle in expired_circles:
            if circle.predicted_collision and not circle.actual_collision and self._sim().get("enable_actual_collision_tracking", False):
                self.state.stats.false_positive_candidates += 1
            if not circle.actual_collision and self._sim().get("enable_actual_collision_tracking", False):
                self.state.stats.actual_misses += 1
        self.state.stats.expired += before - len(self.state.circles)

    def move_target(self, dt_s: float) -> None:
        self.state.target.x = (self.state.target.x + self.state.target.speed_px_s * dt_s) % self.state.width

    def set_circle_speed(self, speed_px_s: float) -> None:
        self.settings["simulation"]["circle_speed_px_s"] = max(0.0, float(speed_px_s))

    def set_target_speed(self, speed_px_s: float) -> None:
        self.settings["simulation"]["target_speed_px_s"] = float(speed_px_s)
        self.state.target.speed_px_s = float(speed_px_s)

    def set_spawn_attempts(self, attempts: int) -> None:
        self.settings["simulation"]["spawn_attempts_per_frame"] = max(0, int(attempts))

    def set_spawn_probability(self, probability: float) -> None:
        self.settings["simulation"]["spawn_probability"] = min(1.0, max(0.0, float(probability)))

    def set_circle_radius(self, radius: float) -> None:
        value = max(1.0, float(radius))
        self.settings["simulation"]["circle_radius"] = value

    def set_target_size(self, width: float, height: float) -> None:
        self.state.target.width = max(1.0, float(width))
        self.state.target.height = max(1.0, float(height))
        self.state.target.y = self.state.height - self.state.target.height
        self.settings["simulation"]["target_width"] = self.state.target.width
        self.settings["simulation"]["target_height"] = self.state.target.height

    def set_prediction_mode(self, mode: str) -> None:
        self.settings["simulation"]["prediction_mode"] = str(mode)

    def sync_shapes_to_settings(self) -> None:
        self.settings["custom_shapes"] = shapes_to_dicts(self.state.custom_shapes)

    def sync_automation_to_settings(self) -> None:
        self.settings.setdefault("automation", {})["channels"] = channels_to_dicts(self.automation_channels)


def run_headless_simulation(settings: Mapping[str, Any], frames: int = 300, dt_s: Optional[float] = None) -> dict:
    """Run a deterministic headless simulation and return summary metrics."""
    sim = RainSimulation(settings)
    fps = int(settings.get("simulation", {}).get("fps", 60))
    if dt_s is None:
        dt_s = 1.0 / max(1, fps)
    for _ in range(max(0, int(frames))):
        sim.step(dt_s)
    return sim.state.summary()
