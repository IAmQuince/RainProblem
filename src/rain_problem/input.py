"""Pygame input handling."""

from __future__ import annotations

from .settings import default_settings, normalize_settings


class InputResult:
    """Frame-local event results returned to the app loop."""

    def __init__(self) -> None:
        self.should_exit = False
        self.write_diagnostics = False
        self.save_screenshot = False
        self.reset = False
        self.reload_og_defaults = False
        self.resize: tuple[int, int] | None = None


def handle_events(pygame: object, simulation: object, settings: dict) -> InputResult:
    """Handle one frame of Pygame events."""
    result = InputResult()
    for event in pygame.event.get():  # type: ignore[attr-defined]
        if event.type == pygame.QUIT:  # type: ignore[attr-defined]
            result.should_exit = True
        elif event.type == pygame.VIDEORESIZE:  # type: ignore[attr-defined]
            result.resize = (event.w, event.h)
        elif event.type == pygame.KEYDOWN:  # type: ignore[attr-defined]
            key = event.key
            if key == pygame.K_ESCAPE:  # type: ignore[attr-defined]
                result.should_exit = True
            elif key == pygame.K_SPACE:  # type: ignore[attr-defined]
                simulation.state.paused = not simulation.state.paused  # type: ignore[attr-defined]
            elif key == pygame.K_r:  # type: ignore[attr-defined]
                result.reset = True
            elif key == pygame.K_h or key == pygame.K_F1:  # type: ignore[attr-defined]
                settings["visuals"]["show_help"] = not settings["visuals"].get("show_help", False)
            elif key == pygame.K_d:  # type: ignore[attr-defined]
                result.write_diagnostics = True
            elif key == pygame.K_s:  # type: ignore[attr-defined]
                result.save_screenshot = True
            elif key == pygame.K_p:  # type: ignore[attr-defined]
                settings["visuals"]["show_prediction_overlay"] = not settings["visuals"].get("show_prediction_overlay", False)
            elif key == pygame.K_o:  # type: ignore[attr-defined]
                result.reload_og_defaults = True
            elif key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):  # type: ignore[attr-defined]
                simulation.set_circle_speed(settings["simulation"]["circle_speed_px_s"] + 30.0)  # type: ignore[attr-defined]
            elif key in (pygame.K_MINUS, pygame.K_KP_MINUS):  # type: ignore[attr-defined]
                simulation.set_circle_speed(settings["simulation"]["circle_speed_px_s"] - 30.0)  # type: ignore[attr-defined]
            elif key == pygame.K_LEFT:  # type: ignore[attr-defined]
                simulation.set_target_speed(settings["simulation"]["target_speed_px_s"] - 30.0)  # type: ignore[attr-defined]
            elif key == pygame.K_RIGHT:  # type: ignore[attr-defined]
                simulation.set_target_speed(settings["simulation"]["target_speed_px_s"] + 30.0)  # type: ignore[attr-defined]
            elif key == pygame.K_LEFTBRACKET:  # type: ignore[attr-defined]
                simulation.set_spawn_attempts(settings["simulation"]["spawn_attempts_per_frame"] - 1)  # type: ignore[attr-defined]
            elif key == pygame.K_RIGHTBRACKET:  # type: ignore[attr-defined]
                simulation.set_spawn_attempts(settings["simulation"]["spawn_attempts_per_frame"] + 1)  # type: ignore[attr-defined]
    return result


def apply_og_defaults(settings: dict) -> None:
    """Reset settings dictionary to built-in OG defaults."""
    settings.clear()
    settings.update(default_settings())
    normalize_settings(settings)
