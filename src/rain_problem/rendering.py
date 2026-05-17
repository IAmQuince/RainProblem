"""Pygame rendering helpers.

Pygame is imported lazily so package import and headless tests do not require
a graphical environment.
"""

from __future__ import annotations

from typing import Any, Mapping

from .model import SimulationState
from .prediction import predict_target_x_at_time, wrapped_interval_segments


def _pygame():
    try:
        import pygame  # type: ignore
    except Exception as exc:  # pragma: no cover - environment-dependent
        raise RuntimeError("Pygame is required for graphical mode. Nothing was installed or changed. Run optional_install_user_dependencies.bat or install pygame manually if you want classic mode.") from exc
    return pygame


def rgb(value: Any) -> tuple[int, int, int]:
    if isinstance(value, (list, tuple)) and len(value) >= 3:
        return (int(value[0]), int(value[1]), int(value[2]))
    return (255, 255, 255)


def draw_frame(screen: Any, state: SimulationState, settings: Mapping[str, Any], font: Any | None = None) -> None:
    pygame = _pygame()
    visuals = settings["visuals"]
    screen.fill(rgb(visuals["background_color"]))

    if visuals.get("show_prediction_overlay", False):
        draw_prediction_overlay(screen, state, settings)

    draw_target(screen, state, settings)
    draw_custom_shapes(screen, state, settings)
    for circle in state.circles:
        if circle.actual_collision and not circle.predicted_collision:
            color = rgb(visuals.get("false_negative_color", [255, 180, 0]))
        else:
            color = rgb(visuals["predicted_collision_color"] if circle.predicted_collision else visuals["safe_color"])
        pygame.draw.circle(screen, color, (int(circle.x), int(circle.y)), int(circle.radius))
        if circle.actual_collision:
            pygame.draw.circle(screen, rgb(visuals.get("actual_collision_outline_color", [255, 255, 255])), (int(circle.x), int(circle.y)), int(circle.radius) + 2, 1)

    if visuals.get("show_hud", True) and font is not None:
        draw_hud(screen, state, settings, font)
    if visuals.get("show_help", False) and font is not None:
        draw_help(screen, state, settings, font)


def draw_target(screen: Any, state: SimulationState, settings: Mapping[str, Any]) -> None:
    pygame = _pygame()
    target = state.target
    color = rgb(settings["visuals"]["target_color"])
    for start, end in wrapped_interval_segments(target.x, target.width, state.width):
        pygame.draw.rect(screen, color, pygame.Rect(int(start), int(target.y), int(end - start), int(target.height)))


def draw_custom_shapes(screen: Any, state: SimulationState, settings: Mapping[str, Any]) -> None:
    pygame = _pygame()
    for shape in getattr(state, "custom_shapes", []):
        if not getattr(shape, "active", True):
            continue
        color = rgb(getattr(shape, "color", settings.get("visuals", {}).get("custom_shape_color", [90, 160, 255])))
        kind = getattr(shape, "kind", "rectangle")
        if kind == "circle":
            pygame.draw.circle(screen, color, (int(shape.x), int(shape.y)), int(shape.radius * shape.scale), 2)
        elif kind == "polygon":
            points = [(int(x), int(y)) for x, y in getattr(shape, "points", [])]
            if len(points) >= 2:
                pygame.draw.lines(screen, color, len(points) >= 3, points, 2)
        else:
            pygame.draw.rect(screen, color, pygame.Rect(int(shape.x), int(shape.y), int(shape.width * shape.scale), int(shape.height * shape.scale)), 2)


def draw_prediction_overlay(screen: Any, state: SimulationState, settings: Mapping[str, Any]) -> None:
    pygame = _pygame()
    color = rgb(settings["visuals"].get("overlay_color", [120, 120, 120]))
    target = state.target
    top_y = state.height - target.height
    for circle in state.circles[:300]:
        if circle.speed_px_s <= 0:
            continue
        time_to_top = max(0.0, (top_y - circle.y) / circle.speed_px_s)
        future_target_x = predict_target_x_at_time(target, time_to_top, state.width)
        # Draw a simple future target marker at top-intercept time.
        for start, end in wrapped_interval_segments(future_target_x, target.width, state.width):
            pygame.draw.rect(screen, color, pygame.Rect(int(start), int(top_y), int(end - start), 2))
        pygame.draw.line(screen, color, (int(circle.x), int(circle.y)), (int(circle.x), int(top_y)), 1)


def draw_hud(screen: Any, state: SimulationState, settings: Mapping[str, Any], font: Any) -> None:
    visuals = settings["visuals"]
    sim = settings["simulation"]
    status = "PAUSED" if state.paused else "LIVE"
    lines = [
        f"Rain Problem [{status}] frames={state.stats.frames} active={len(state.circles)} spawned={state.stats.spawned}",
        f"hit_rate={state.summary().get('hit_rate_percent', 0):.1f}% actual={state.stats.actual_collisions} shapes={len(getattr(state, 'custom_shapes', []))} active-predicted hit={state.stats.current_predicted_collisions} safe={state.stats.current_predicted_safe} target_speed={sim['target_speed_px_s']:.1f}px/s circle_speed={sim['circle_speed_px_s']:.1f}px/s",
        "H/F1 help | Space pause | R reset | P overlay | D diagnostics | S screenshot | Esc exit | no auto-install launchers",
    ]
    y = 8
    for line in lines:
        surf = font.render(line, True, rgb(visuals["hud_color"]))
        screen.blit(surf, (8, y))
        y += surf.get_height() + 3


def draw_help(screen: Any, state: SimulationState, settings: Mapping[str, Any], font: Any) -> None:
    pygame = _pygame()
    visuals = settings["visuals"]
    panel = pygame.Rect(40, 70, max(240, min(720, state.width - 80)), max(180, min(430, state.height - 100)))
    pygame.draw.rect(screen, rgb(visuals["help_background_color"]), panel)
    pygame.draw.rect(screen, rgb(visuals["hud_color"]), panel, 1)
    lines = [
        "Rain Problem Controls",
        "Space: pause/resume",
        "R: reset simulation",
        "D: write diagnostic report",
        "S: save screenshot",
        "P: toggle prediction overlay",
        "O: reload OG defaults",
        "+/-: adjust circle speed",
        "[/]: adjust spawn attempts",
        "Left/Right: adjust target speed",
        "Esc: exit",
    ]
    x, y = panel.x + 16, panel.y + 16
    for line in lines:
        surf = font.render(line, True, rgb(visuals["hud_color"]))
        screen.blit(surf, (x, y))
        y += surf.get_height() + 8
