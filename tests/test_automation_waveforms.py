from __future__ import annotations

from rain_problem.automation import AutomationChannel, apply_automation, waveform_unit_value
from rain_problem.settings import default_settings


def test_sine_wave_known_quadrants() -> None:
    assert abs(waveform_unit_value("sine", 0.0, 1.0, 0.0) - 0.0) < 1e-9
    assert abs(waveform_unit_value("sine", 0.0, 1.0, 90.0) - 1.0) < 1e-9
    assert abs(waveform_unit_value("sine", 0.0, 1.0, 270.0) + 1.0) < 1e-9


def test_square_wave_respects_duty_cycle() -> None:
    assert waveform_unit_value("pulse", 0.1, 1.0, 0.0, 0.25) == 1.0
    assert waveform_unit_value("pulse", 0.4, 1.0, 0.0, 0.25) == -1.0


def test_automation_application_clamps_spawn_probability() -> None:
    settings = default_settings()
    ch = AutomationChannel(
        id="probe",
        label="Probe",
        target_path="simulation.spawn_probability",
        enabled=True,
        waveform="constant_offset",
        base_value=2.0,
        amplitude=0.0,
        min_value=0.0,
        max_value=1.0,
    )
    effective = apply_automation(settings, 0.0, [ch])
    assert effective["simulation"]["spawn_probability"] == 1.0
    assert settings["simulation"]["spawn_probability"] == 0.5
