"""Collision prediction helpers for Rain Problem.

Revision R03 replaces the first package's endpoint-only prediction with a
swept relative-motion predictor.  The OG script checked only two future
positions: the target at the top of the rectangle and at the bottom of the
screen.  That misses particles that enter through the moving front face while
the particle is already vertically inside the rectangle.  The default predictor
now solves the time interval during which vertical overlap is possible and then
intersects it with horizontal-overlap intervals for wrapped target copies.

The original endpoint predictor is retained as ``predict_circle_target_collision_legacy``
so the frozen baseline remains explainable and testable.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, floor, isfinite, inf
from typing import Iterable, List, Optional, Tuple

from .model import CircleState, TargetState

Interval = Tuple[float, float]


@dataclass(frozen=True)
class PredictionResult:
    """Detailed result for one particle/target prediction."""

    will_collide: bool
    impact_time_s: Optional[float] = None
    reason: str = "safe"


def overlaps_1d(a_min: float, a_max: float, b_min: float, b_max: float) -> bool:
    """Return True when closed one-dimensional intervals overlap."""
    if a_min > a_max:
        a_min, a_max = a_max, a_min
    if b_min > b_max:
        b_min, b_max = b_max, b_min
    return not (a_max < b_min or a_min > b_max)


def wrapped_interval_segments(start: float, width: float, world_width: float) -> List[Interval]:
    """Split a wrapped interval into screen-space intervals."""
    if world_width <= 0:
        raise ValueError("world_width must be positive")
    if width <= 0:
        return []
    if width >= world_width:
        return [(0.0, float(world_width))]
    start = start % world_width
    end = start + width
    if end <= world_width:
        return [(start, end)]
    return [(start, float(world_width)), (0.0, end - world_width)]


def circle_interval_segments(circle_x: float, radius: float, world_width: float) -> List[Interval]:
    """Return one or two horizontal intervals for an edge-straddling circle."""
    return wrapped_interval_segments(circle_x - radius, radius * 2.0, world_width)


def any_overlap(a_segments: Iterable[Interval], b_segments: Iterable[Interval]) -> bool:
    """Return True if any pair of interval segments overlaps."""
    b_list = list(b_segments)
    for a_min, a_max in a_segments:
        for b_min, b_max in b_list:
            if overlaps_1d(a_min, a_max, b_min, b_max):
                return True
    return False


def predict_target_x_at_time(target: TargetState, time_s: float, world_width: float) -> float:
    """Predict target x-position after *time_s* seconds."""
    return (target.x + target.speed_px_s * time_s) % world_width


def predict_collision_at_y(circle: CircleState, target: TargetState, check_y: float, world_width: float) -> bool:
    """Legacy endpoint check: predict overlap when the falling circle reaches *check_y*."""
    if circle.speed_px_s <= 0:
        return False
    time_s = (check_y - circle.y) / circle.speed_px_s
    if time_s < 0:
        return False
    target_x = predict_target_x_at_time(target, time_s, world_width)
    circle_segments = circle_interval_segments(circle.x, circle.radius, world_width)
    target_segments = wrapped_interval_segments(target_x, target.width, world_width)
    return any_overlap(circle_segments, target_segments)


def predict_circle_target_collision_legacy(
    circle: CircleState, target: TargetState, world_height: float, world_width: float
) -> bool:
    """Original package predictor: check target top and screen bottom endpoints only."""
    target_top_y = world_height - target.height
    if predict_collision_at_y(circle, target, target_top_y, world_width):
        return True
    return predict_collision_at_y(circle, target, world_height, world_width)


def _linear_interval(value0: float, velocity: float, low: float, high: float) -> Optional[Interval]:
    """Return time interval where value0 + velocity*t is inside [low, high]."""
    if low > high:
        low, high = high, low
    if abs(velocity) < 1.0e-12:
        if low <= value0 <= high:
            return (-inf, inf)
        return None
    t_a = (low - value0) / velocity
    t_b = (high - value0) / velocity
    return (min(t_a, t_b), max(t_a, t_b))


def _intersect_intervals(a: Interval, b: Interval) -> Optional[Interval]:
    start = max(a[0], b[0])
    end = min(a[1], b[1])
    if start <= end:
        return (start, end)
    return None


def _vertical_overlap_time(circle: CircleState, target: TargetState) -> Optional[Interval]:
    """Return t interval where circle and target overlap vertically."""
    if circle.speed_px_s <= 0:
        # Static or upward particles are outside the current falling-rain model.
        return None
    target_top = target.y
    target_bottom = target.y + target.height
    # Circle overlaps target vertically when center is between top-r and bottom+r.
    t_enter = (target_top - circle.radius - circle.y) / circle.speed_px_s
    t_exit = (target_bottom + circle.radius - circle.y) / circle.speed_px_s
    start, end = min(t_enter, t_exit), max(t_enter, t_exit)
    start = max(0.0, start)
    if end < 0.0 or start > end:
        return None
    return (start, end)


def _copy_index_range(circle: CircleState, target: TargetState, world_width: float, time_window: Interval) -> range:
    """Return wrapped-copy indexes worth testing for the target.

    The target is solved in unwrapped coordinates.  We test periodic copies of
    the target whose swept span can plausibly touch the particle center.
    """
    if world_width <= 0:
        return range(0, 0)
    t0, t1 = time_window
    if not isfinite(t0):
        t0 = 0.0
    if not isfinite(t1):
        # Falling particles have a finite vertical interval, but keep this safe.
        t1 = t0 + 10.0
    x_a = target.x + target.speed_px_s * t0
    x_b = target.x + target.speed_px_s * t1
    swept_min = min(x_a, x_b) - target.width - circle.radius
    swept_max = max(x_a, x_b) + target.width + circle.radius
    k_min = int(floor((circle.x - swept_max) / world_width)) - 1
    k_max = int(ceil((circle.x - swept_min) / world_width)) + 1
    # Avoid pathological ranges if a user enters extreme speeds.
    if k_max - k_min > 200:
        center = int(round((circle.x - target.x) / world_width))
        return range(center - 100, center + 101)
    return range(k_min, k_max + 1)


def predict_circle_target_collision_result(
    circle: CircleState,
    target: TargetState,
    world_height: float,
    world_width: float,
    mode: str = "continuous_swept_interval",
) -> PredictionResult:
    """Predict collision and return detail for coloring, metrics, and explanation."""
    mode = (mode or "continuous_swept_interval").lower()
    if mode in {"top_or_bottom", "og_spawn_snapshot"}:
        will = predict_circle_target_collision_legacy(circle, target, world_height, world_width)
        return PredictionResult(will_collide=will, reason="legacy_top_or_bottom" if will else "safe")

    if world_width <= 0 or world_height <= 0 or circle.radius < 0 or target.width <= 0 or target.height <= 0:
        return PredictionResult(False, reason="invalid_geometry")

    vertical_interval = _vertical_overlap_time(circle, target)
    if vertical_interval is None:
        return PredictionResult(False, reason="no_vertical_overlap_time")

    # Horizontal overlap condition in relative coordinates:
    #   target_x(t) - radius <= circle_x <= target_x(t) + target_width + radius
    # which is equivalent to:
    #   circle_x - target_x(t) in [-radius, target_width + radius]
    relative_velocity = -target.speed_px_s
    best_time: Optional[float] = None
    best_reason = "safe"

    for copy_index in _copy_index_range(circle, target, world_width, vertical_interval):
        target_copy_start_x = target.x + copy_index * world_width
        relative_x0 = circle.x - target_copy_start_x
        h_interval = _linear_interval(relative_x0, relative_velocity, -circle.radius, target.width + circle.radius)
        if h_interval is None:
            continue
        hit_interval = _intersect_intervals(vertical_interval, h_interval)
        if hit_interval is None:
            continue
        impact_t = max(0.0, hit_interval[0])
        if best_time is None or impact_t < best_time:
            best_time = impact_t
            # Add a lightweight reason that helps debug front-face issues.
            if abs(target.speed_px_s) < 1.0e-12:
                best_reason = "static_overlap"
            elif hit_interval[0] > vertical_interval[0] + 1.0e-9 and hit_interval[0] < vertical_interval[1] - 1.0e-9:
                best_reason = "swept_front_face"
            else:
                best_reason = "swept_interval"

    if best_time is None:
        return PredictionResult(False, reason="safe")
    return PredictionResult(True, impact_time_s=best_time, reason=best_reason)


def predict_circle_target_collision(
    circle: CircleState,
    target: TargetState,
    world_height: float,
    world_width: float,
    mode: str = "continuous_swept_interval",
) -> bool:
    """Predict whether the circle should be classified as a future collision."""
    return predict_circle_target_collision_result(circle, target, world_height, world_width, mode=mode).will_collide


def circle_overlaps_target_now(circle: CircleState, target: TargetState, world_width: float) -> bool:
    """Return True when a circle currently overlaps the wrapped target rectangle."""
    if not overlaps_1d(circle.y - circle.radius, circle.y + circle.radius, target.y, target.y + target.height):
        return False
    circle_segments = circle_interval_segments(circle.x, circle.radius, world_width)
    target_segments = wrapped_interval_segments(target.x, target.width, world_width)
    return any_overlap(circle_segments, target_segments)
