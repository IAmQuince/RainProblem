"""Application entry points."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping, Optional

from .diagnostics import generate_diagnostic_report
from .paths import screenshots_dir
from .settings import load_settings
from .simulation import RainSimulation, run_headless_simulation


def run_headless(settings: Mapping[str, Any], frames: int = 300) -> dict:
    """Run headless simulation and return summary."""
    return run_headless_simulation(settings, frames=frames)


def run_qt(settings: dict | None = None, settings_path: Optional[str] = None) -> int:
    """Run the dockable PySide6 GUI."""
    if settings is None:
        settings = load_settings(settings_path)
    try:
        from .qt_gui import run_qt_app
    except RuntimeError as exc:
        # qt_gui raises RuntimeError only for optional GUI dependency failures.
        print(str(exc))
        print("Nothing was installed or changed.")
        print("To install optional GUI dependencies, run optional_install_user_dependencies.bat or install PySide6 manually.")
        print(f"Original import error: {type(exc).__name__}: {exc}")
        return 2
    except Exception as exc:
        print("Dockable GUI startup import failed.")
        print("This is an internal package error, not necessarily a missing dependency.")
        print(f"Original import error: {type(exc).__name__}: {exc}")
        return 3
    return run_qt_app(settings, settings_path=settings_path)


def run_pygame(settings: dict | None = None) -> int:
    """Run graphical Pygame classic frontend."""
    if settings is None:
        settings = load_settings()
    try:
        import pygame  # type: ignore
    except Exception as exc:
        print("Pygame is required for classic graphical mode.")
        print("Nothing was installed or changed.")
        print("To install optional graphics dependencies, run optional_install_user_dependencies.bat or install pygame manually.")
        print(f"Original import error: {type(exc).__name__}: {exc}")
        return 2

    from .input import apply_og_defaults, handle_events
    from .rendering import draw_frame

    pygame.init()
    flags = pygame.RESIZABLE if settings["window"].get("resizable", True) else 0
    screen = pygame.display.set_mode((settings["window"]["width"], settings["window"]["height"]), flags)
    pygame.display.set_caption(settings["window"].get("caption", "Rain Problem"))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 20)
    simulation = RainSimulation(settings)

    running = True
    while running:
        dt_ms = clock.tick(int(settings["simulation"]["fps"]))
        dt_s = dt_ms / 1000.0
        events = handle_events(pygame, simulation, settings)
        if events.should_exit:
            running = False
        if events.reload_og_defaults:
            apply_og_defaults(settings)
            simulation = RainSimulation(settings)
            flags = pygame.RESIZABLE if settings["window"].get("resizable", True) else 0
            screen = pygame.display.set_mode((settings["window"]["width"], settings["window"]["height"]), flags)
        if events.reset:
            simulation.reset()
        if events.resize:
            w, h = events.resize
            settings["window"]["width"] = w
            settings["window"]["height"] = h
            simulation.resize(w, h)
            screen = pygame.display.set_mode((w, h), flags)
        if events.write_diagnostics:
            path = generate_diagnostic_report()
            print(f"Diagnostic report written: {path}")
        if events.save_screenshot:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = screenshots_dir() / f"rain_problem_{stamp}.png"
            pygame.image.save(screen, str(path))
            print(f"Screenshot saved: {path}")

        simulation.step(dt_s)
        draw_frame(screen, simulation.state, settings, font)
        pygame.display.flip()

    pygame.quit()
    return 0


def run_app(settings: dict | None = None, gui: str = "auto", settings_path: Optional[str] = None) -> int:
    """Run a graphical frontend.

    ``gui='auto'`` prefers the dockable Qt studio frontend and falls back to the
    Pygame classic frontend when PySide6 is unavailable.
    """
    if settings is None:
        settings = load_settings(settings_path)
    gui = (gui or "auto").lower()
    if gui == "qt":
        return run_qt(settings, settings_path=settings_path)
    if gui == "pygame":
        return run_pygame(settings)
    qt_result = run_qt(settings, settings_path=settings_path)
    if qt_result == 0:
        return 0
    print("Falling back to Pygame classic frontend.")
    return run_pygame(settings)
