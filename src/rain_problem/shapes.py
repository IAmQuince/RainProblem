"""Custom obstacle shape definitions and serialization."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Mapping


@dataclass
class CustomShape:
    """A user-configurable obstacle shape."""

    id: str
    label: str
    kind: str
    x: float = 0.0
    y: float = 0.0
    width: float = 80.0
    height: float = 60.0
    radius: float = 40.0
    points: list[tuple[float, float]] = field(default_factory=list)
    active: bool = True
    color: list[int] = field(default_factory=lambda: [90, 160, 255])
    rotation_deg: float = 0.0
    scale: float = 1.0

    @classmethod
    def from_dict(cls, data: Mapping[str, Any], index: int = 1) -> "CustomShape":
        pts: list[tuple[float, float]] = []
        raw_points = data.get("points", [])
        if isinstance(raw_points, list):
            for item in raw_points:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    pts.append((float(item[0]), float(item[1])))
        kind = str(data.get("kind", "rectangle"))
        if kind not in {"rectangle", "circle", "polygon"}:
            kind = "rectangle"
        return cls(
            id=str(data.get("id", f"shape_{index}")),
            label=str(data.get("label", f"Shape {index}")),
            kind=kind,
            x=float(data.get("x", 0.0)),
            y=float(data.get("y", 0.0)),
            width=max(1.0, float(data.get("width", 80.0))),
            height=max(1.0, float(data.get("height", 60.0))),
            radius=max(1.0, float(data.get("radius", 40.0))),
            points=pts,
            active=bool(data.get("active", True)),
            color=normalize_color(data.get("color", [90, 160, 255])),
            rotation_deg=float(data.get("rotation_deg", 0.0)),
            scale=max(0.05, float(data.get("scale", 1.0))),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "kind": self.kind,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "radius": self.radius,
            "points": [[float(x), float(y)] for x, y in self.points],
            "active": self.active,
            "color": list(self.color),
            "rotation_deg": self.rotation_deg,
            "scale": self.scale,
        }

    def world_points(self) -> list[tuple[float, float]]:
        """Return polygon points in world coordinates.

        For first-pass classroom reliability, stored polygon points are treated
        as absolute world points.  Rectangle/circle use x/y dimensions directly.
        """
        return [(float(x), float(y)) for x, y in self.points]


def normalize_color(value: Any) -> list[int]:
    if not isinstance(value, (list, tuple)) or len(value) < 3:
        return [90, 160, 255]
    return [max(0, min(255, int(value[0]))), max(0, min(255, int(value[1]))), max(0, min(255, int(value[2])))]


def shapes_from_settings(settings: Mapping[str, Any]) -> list[CustomShape]:
    section = settings.get("custom_shapes", []) if isinstance(settings, Mapping) else []
    result: list[CustomShape] = []
    if isinstance(section, list):
        for idx, item in enumerate(section, start=1):
            if isinstance(item, Mapping):
                result.append(CustomShape.from_dict(item, idx))
    return result


def shapes_to_dicts(shapes: Iterable[CustomShape]) -> list[Dict[str, Any]]:
    return [shape.to_dict() for shape in shapes]


def next_shape_id(shapes: Iterable[CustomShape]) -> str:
    used = {shape.id for shape in shapes}
    idx = 1
    while f"shape_{idx}" in used:
        idx += 1
    return f"shape_{idx}"
