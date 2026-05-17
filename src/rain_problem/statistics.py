"""Statistics helpers for Rain Problem sessions."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Mapping


@dataclass
class ShapeStats:
    shape_id: str
    label: str
    actual_hits: int = 0
    predicted_hits: int = 0
    last_hit_time_s: float | None = None
    cumulative_contact_time_s: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "shape_id": self.shape_id,
            "label": self.label,
            "actual_hits": self.actual_hits,
            "predicted_hits": self.predicted_hits,
            "last_hit_time_s": self.last_hit_time_s,
            "cumulative_contact_time_s": self.cumulative_contact_time_s,
        }


STAT_EXPLANATIONS = {
    "hit_rate_percent": "Hit rate is the percentage of spawned drops that have actually contacted a target or custom shape.",
    "prediction_accuracy_percent": "Prediction accuracy compares predicted outcomes against observed overlaps when actual collision auditing is enabled.",
    "false_positive_count": "A false positive candidate is a drop predicted to hit that has not been observed hitting before it expired.",
    "false_negative_count": "A false negative candidate is a drop observed hitting even though the current predictor called it safe.",
    "per_shape_hits": "Per-shape hits show how obstacle geometry changes where falling drops make contact.",
}


def summary_metrics(raw_summary: Mapping[str, Any]) -> Dict[str, Any]:
    spawned = max(0, int(raw_summary.get("spawned", 0)))
    actual = max(0, int(raw_summary.get("actual_collisions", 0)))
    false_pos = max(0, int(raw_summary.get("false_positive_candidates", 0)))
    false_neg = max(0, int(raw_summary.get("false_negative_candidates", 0)))
    comparable = actual + false_pos + false_neg
    accuracy = 100.0 if comparable == 0 else max(0.0, 100.0 * (actual - false_neg) / comparable)
    return {
        "hit_rate_percent": 0.0 if spawned == 0 else 100.0 * actual / spawned,
        "prediction_accuracy_percent": accuracy,
        "false_positive_count": false_pos,
        "false_negative_count": false_neg,
    }


def export_statistics_csv(path: str | Path, summary: Mapping[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    metrics = summary_metrics(summary)
    with p.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["metric", "value"])
        for key, value in summary.items():
            if key != "per_shape_stats":
                writer.writerow([key, value])
        for key, value in metrics.items():
            writer.writerow([key, value])
        writer.writerow([])
        writer.writerow(["shape_id", "label", "actual_hits", "predicted_hits", "last_hit_time_s", "cumulative_contact_time_s"])
        per_shape = summary.get("per_shape_stats", {})
        if isinstance(per_shape, Mapping):
            for sid, item in per_shape.items():
                if isinstance(item, Mapping):
                    writer.writerow([
                        sid,
                        item.get("label", sid),
                        item.get("actual_hits", 0),
                        item.get("predicted_hits", 0),
                        item.get("last_hit_time_s", ""),
                        item.get("cumulative_contact_time_s", 0.0),
                    ])


def explain_statistic(name: str) -> str:
    return STAT_EXPLANATIONS.get(name, "This statistic is tracked from the current simulation session and may be reset without changing saved profiles.")
