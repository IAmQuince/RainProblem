"""Low-frequency automation channels for Rain Problem variables.

Automation channels never mutate saved base settings directly.  They are
applied to a deep-copied effective runtime settings dictionary at each
simulation step.
"""

from __future__ import annotations

import copy
import math
import random
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Mapping, MutableMapping

AUTOMATABLE_TARGETS = [
    "simulation.circle_speed_px_s",
    "simulation.circle_radius",
    "simulation.spawn_probability",
    "simulation.spawn_attempts_per_frame",
    "simulation.target_speed_px_s",
    "simulation.target_width",
    "simulation.target_height",
    "simulation.wind_px_s",
    "visuals.overlay_alpha",
]

WAVEFORMS = [
    "sine",
    "triangle",
    "square",
    "saw_up",
    "saw_down",
    "pulse",
    "noise_sample_hold",
    "random_walk",
    "constant_offset",
]

BOUNDS = {
    "simulation.circle_speed_px_s": (0.0, 5000.0),
    "simulation.circle_radius": (1.0, 100.0),
    "simulation.spawn_probability": (0.0, 1.0),
    "simulation.spawn_attempts_per_frame": (0.0, 1000.0),
    "simulation.target_speed_px_s": (-5000.0, 5000.0),
    "simulation.target_width": (1.0, 2000.0),
    "simulation.target_height": (1.0, 2000.0),
    "simulation.wind_px_s": (-5000.0, 5000.0),
    "visuals.overlay_alpha": (0.0, 1.0),
}

INTEGER_TARGETS = {"simulation.spawn_attempts_per_frame", "simulation.circle_radius", "simulation.target_width", "simulation.target_height"}


@dataclass
class AutomationChannel:
    """One configurable LFO/modulation channel."""

    id: str
    label: str
    target_path: str
    enabled: bool = False
    waveform: str = "sine"
    base_value: float = 0.0
    amplitude: float = 1.0
    frequency_hz: float = 0.1
    phase_deg: float = 0.0
    duty_cycle: float = 0.5
    min_value: float | None = None
    max_value: float | None = None
    clamp_enabled: bool = True
    offset: float = 0.0
    seed: int | None = None
    units: str = ""
    _last_hold_index: int = field(default=-1, repr=False, compare=False)
    _last_hold_value: float = field(default=0.0, repr=False, compare=False)
    _random_walk_value: float = field(default=0.0, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "AutomationChannel":
        return cls(
            id=str(data.get("id", "auto_1")),
            label=str(data.get("label", data.get("id", "Automation 1"))),
            target_path=str(data.get("target_path", "simulation.target_speed_px_s")),
            enabled=bool(data.get("enabled", False)),
            waveform=str(data.get("waveform", "sine")) if str(data.get("waveform", "sine")) in WAVEFORMS else "sine",
            base_value=float(data.get("base_value", 0.0)),
            amplitude=float(data.get("amplitude", 1.0)),
            frequency_hz=max(0.0, float(data.get("frequency_hz", 0.1))),
            phase_deg=float(data.get("phase_deg", 0.0)),
            duty_cycle=min(1.0, max(0.0, float(data.get("duty_cycle", 0.5)))),
            min_value=None if data.get("min_value") is None else float(data.get("min_value")),
            max_value=None if data.get("max_value") is None else float(data.get("max_value")),
            clamp_enabled=bool(data.get("clamp_enabled", True)),
            offset=float(data.get("offset", 0.0)),
            seed=None if data.get("seed") is None else int(data.get("seed")),
            units=str(data.get("units", "")),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "target_path": self.target_path,
            "enabled": self.enabled,
            "waveform": self.waveform,
            "base_value": self.base_value,
            "amplitude": self.amplitude,
            "frequency_hz": self.frequency_hz,
            "phase_deg": self.phase_deg,
            "duty_cycle": self.duty_cycle,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "clamp_enabled": self.clamp_enabled,
            "offset": self.offset,
            "seed": self.seed,
            "units": self.units,
        }

    def value_at(self, time_s: float) -> float:
        """Return the channel's effective value at *time_s*."""
        raw = self.base_value + self.offset + self.amplitude * waveform_unit_value(self.waveform, time_s, self.frequency_hz, self.phase_deg, self.duty_cycle, self)
        if self.clamp_enabled:
            raw = clamp_value(raw, self.target_path, self.min_value, self.max_value)
        if self.target_path in INTEGER_TARGETS:
            return float(int(round(raw)))
        return float(raw)


def waveform_unit_value(waveform: str, time_s: float, frequency_hz: float, phase_deg: float = 0.0, duty_cycle: float = 0.5, channel: AutomationChannel | None = None) -> float:
    """Return a normalized waveform value in roughly [-1, 1]."""
    waveform = waveform if waveform in WAVEFORMS else "sine"
    if waveform == "constant_offset":
        return 0.0
    freq = max(0.0, float(frequency_hz))
    phase = (float(phase_deg) / 360.0) % 1.0
    cycle = (time_s * freq + phase) % 1.0 if freq > 0 else phase
    if waveform == "sine":
        return math.sin(2.0 * math.pi * cycle)
    if waveform == "triangle":
        return 4.0 * abs(cycle - 0.5) - 1.0
    if waveform == "square":
        return 1.0 if cycle < 0.5 else -1.0
    if waveform == "pulse":
        return 1.0 if cycle < min(1.0, max(0.0, duty_cycle)) else -1.0
    if waveform == "saw_up":
        return 2.0 * cycle - 1.0
    if waveform == "saw_down":
        return 1.0 - 2.0 * cycle
    if waveform == "noise_sample_hold":
        if channel is None:
            return 0.0
        hold_index = int(math.floor(time_s * max(freq, 1e-9))) if freq > 0 else 0
        if hold_index != channel._last_hold_index:
            rng = random.Random((channel.seed or 0) + hold_index * 7919)
            channel._last_hold_value = rng.uniform(-1.0, 1.0)
            channel._last_hold_index = hold_index
        return channel._last_hold_value
    if waveform == "random_walk":
        if channel is None:
            return 0.0
        hold_index = int(math.floor(time_s * max(freq, 1e-9))) if freq > 0 else 0
        if hold_index != channel._last_hold_index:
            rng = random.Random((channel.seed or 0) + hold_index * 3571)
            channel._random_walk_value = max(-1.0, min(1.0, channel._random_walk_value + rng.uniform(-0.25, 0.25)))
            channel._last_hold_index = hold_index
        return channel._random_walk_value
    return 0.0


def clamp_value(value: float, target_path: str, min_value: float | None = None, max_value: float | None = None) -> float:
    lo, hi = BOUNDS.get(target_path, (-1.0e12, 1.0e12))
    if min_value is not None:
        lo = max(lo, float(min_value))
    if max_value is not None:
        hi = min(hi, float(max_value))
    if hi < lo:
        hi = lo
    return max(lo, min(hi, float(value)))


def channels_from_settings(settings: Mapping[str, Any]) -> list[AutomationChannel]:
    """Read automation channels from a settings/profile dictionary."""
    section = settings.get("automation", {}) if isinstance(settings, Mapping) else {}
    raw = section.get("channels", []) if isinstance(section, Mapping) else []
    result: list[AutomationChannel] = []
    if isinstance(raw, list):
        for idx, item in enumerate(raw):
            if isinstance(item, Mapping):
                ch = AutomationChannel.from_dict(item)
                if not ch.id:
                    ch.id = f"auto_{idx+1}"
                result.append(ch)
    return result


def channels_to_dicts(channels: Iterable[AutomationChannel]) -> list[Dict[str, Any]]:
    return [ch.to_dict() for ch in channels]


def get_path(mapping: Mapping[str, Any], dotted: str, default: Any = 0.0) -> Any:
    cur: Any = mapping
    for part in dotted.split("."):
        if not isinstance(cur, Mapping) or part not in cur:
            return default
        cur = cur[part]
    return cur


def set_path(mapping: MutableMapping[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    cur: MutableMapping[str, Any] = mapping
    for part in parts[:-1]:
        child = cur.setdefault(part, {})
        if not isinstance(child, MutableMapping):
            child = {}
            cur[part] = child
        cur = child
    cur[parts[-1]] = value


def apply_automation(base_settings: Mapping[str, Any], time_s: float, channels: Iterable[AutomationChannel] | None = None) -> Dict[str, Any]:
    """Return effective runtime settings with enabled automation applied."""
    effective: Dict[str, Any] = copy.deepcopy(dict(base_settings))
    automation_section = effective.setdefault("automation", {})
    if not isinstance(automation_section, MutableMapping):
        automation_section = {}
        effective["automation"] = automation_section
    if not automation_section.get("enable_all", True):
        return effective
    active_channels = list(channels) if channels is not None else channels_from_settings(base_settings)
    for ch in active_channels:
        if not ch.enabled:
            continue
        if ch.target_path not in AUTOMATABLE_TARGETS and not ch.target_path.startswith("custom_shapes."):
            continue
        value = ch.value_at(time_s)
        set_path(effective, ch.target_path, value)
    return effective


def default_channel(target_path: str = "simulation.target_speed_px_s", index: int = 1, base_value: float = 180.0) -> AutomationChannel:
    """Create a conservative default channel for GUI insertion."""
    lo, hi = BOUNDS.get(target_path, (-1000.0, 1000.0))
    amplitude = min(max(abs(base_value) * 0.25, 10.0), (hi - lo) / 4.0 if hi > lo else 10.0)
    return AutomationChannel(
        id=f"auto_{index}",
        label=f"Automation {index}",
        target_path=target_path,
        enabled=False,
        waveform="sine",
        base_value=float(base_value),
        amplitude=float(amplitude),
        frequency_hz=0.1,
        phase_deg=0.0,
        duty_cycle=0.5,
        min_value=lo,
        max_value=hi,
        clamp_enabled=True,
    )
