from rain_problem.settings import default_settings
from rain_problem.simulation import run_headless_simulation


def test_headless_smoke_runs():
    settings = default_settings()
    settings["simulation"]["random_seed"] = 123
    summary = run_headless_simulation(settings, frames=30)
    assert summary["frames"] == 30
    assert summary["spawned"] >= 0
    assert summary["width"] == 800
    assert summary["height"] == 600
