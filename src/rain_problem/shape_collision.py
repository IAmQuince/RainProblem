"""Collision helpers for custom obstacle shapes."""

from __future__ import annotations

import math
from typing import Iterable

from .model import CircleState
from .shapes import CustomShape


def circle_intersects_shape(circle: CircleState, shape: CustomShape) -> bool:
    """Return True when a falling circle intersects a custom shape."""
    if not shape.active:
        return False
    if shape.kind == "circle":
        return distance(circle.x, circle.y, shape.x, shape.y) <= circle.radius + shape.radius * shape.scale
    if shape.kind == "rectangle":
        return circle_intersects_rect(circle.x, circle.y, circle.radius, shape.x, shape.y, shape.width * shape.scale, shape.height * shape.scale)
    if shape.kind == "polygon":
        return circle_intersects_polygon(circle.x, circle.y, circle.radius, shape.world_points())
    return False


def circle_intersects_rect(cx: float, cy: float, radius: float, x: float, y: float, width: float, height: float) -> bool:
    closest_x = min(max(cx, x), x + width)
    closest_y = min(max(cy, y), y + height)
    return distance(cx, cy, closest_x, closest_y) <= radius


def circle_intersects_polygon(cx: float, cy: float, radius: float, points: list[tuple[float, float]]) -> bool:
    if len(points) < 3:
        return False
    if point_in_polygon(cx, cy, points):
        return True
    for a, b in zip(points, points[1:] + points[:1]):
        if point_segment_distance(cx, cy, a[0], a[1], b[0], b[1]) <= radius:
            return True
    return False


def point_in_polygon(x: float, y: float, points: list[tuple[float, float]]) -> bool:
    inside = False
    j = len(points) - 1
    for i in range(len(points)):
        xi, yi = points[i]
        xj, yj = points[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def point_segment_distance(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx = bx - ax
    dy = by - ay
    if dx == 0 and dy == 0:
        return distance(px, py, ax, ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    return distance(px, py, ax + t * dx, ay + t * dy)


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    return math.hypot(x2 - x1, y2 - y1)
