"""Dataclasses for simulation state."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set


@dataclass
class CircleState:
    """State for one falling particle."""

    x: float
    y: float
    radius: float
    speed_px_s: float
    predicted_collision: bool = False
    prediction_reason: str = "safe"
    predicted_impact_time_s: Optional[float] = None
    actual_collision: bool = False
    hit_shape_ids: Set[str] = field(default_factory=set)


@dataclass
class TargetState:
    """State for the moving rectangular target."""

    x: float
    y: float
    width: float
    height: float
    speed_px_s: float


@dataclass
class SimulationStats:
    """Counters useful for HUD, tests, diagnostics, and classroom discussions."""

    frames: int = 0
    elapsed_time_s: float = 0.0
    spawned: int = 0
    expired: int = 0
    predicted_collisions: int = 0
    predicted_safe: int = 0
    current_predicted_collisions: int = 0
    current_predicted_safe: int = 0
    actual_collisions: int = 0
    actual_misses: int = 0
    false_positive_candidates: int = 0
    false_negative_candidates: int = 0
    per_shape_stats: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class SimulationState:
    """Complete mutable simulation state."""

    width: int
    height: int
    target: TargetState
    circles: List[CircleState] = field(default_factory=list)
    custom_shapes: List[Any] = field(default_factory=list)
    stats: SimulationStats = field(default_factory=SimulationStats)
    paused: bool = False

    def summary(self) -> dict:
        """Return a JSON-serializable summary of the current state."""
        spawned = max(0, self.stats.spawned)
        hit_rate = 0.0 if spawned == 0 else 100.0 * self.stats.actual_collisions / spawned
        comparison_count = self.stats.actual_collisions + self.stats.false_positive_candidates + self.stats.false_negative_candidates
        prediction_accuracy = 100.0 if comparison_count == 0 else max(0.0, 100.0 * (comparison_count - self.stats.false_positive_candidates - self.stats.false_negative_candidates) / comparison_count)
        return {
            "width": self.width,
            "height": self.height,
            "frames": self.stats.frames,
            "elapsed_time_s": round(self.stats.elapsed_time_s, 3),
            "spawned": self.stats.spawned,
            "expired": self.stats.expired,
            "active_circles": len(self.circles),
            "predicted_collisions": self.stats.predicted_collisions,
            "predicted_safe": self.stats.predicted_safe,
            "current_predicted_collisions": self.stats.current_predicted_collisions,
            "current_predicted_safe": self.stats.current_predicted_safe,
            "actual_collisions": self.stats.actual_collisions,
            "actual_misses": self.stats.actual_misses,
            "false_positive_candidates": self.stats.false_positive_candidates,
            "false_negative_candidates": self.stats.false_negative_candidates,
            "hit_rate_percent": round(hit_rate, 3),
            "prediction_accuracy_percent": round(prediction_accuracy, 3),
            "target_x": round(self.target.x, 3),
            "custom_shape_count": len(self.custom_shapes),
            "per_shape_stats": self.stats.per_shape_stats,
        }
