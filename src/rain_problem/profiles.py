"""Scenario/profile persistence for Rain Problem."""

from __future__ import annotations

import copy
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Mapping

from .constants import APP_NAME, PACKAGE_ID, PROFILE_SCHEMA_VERSION, REVISION, __version__
from .paths import package_root, runtime_dir
from .settings import default_settings, deep_merge, normalize_settings

PROFILE_DIR = "profiles"


def profiles_dir() -> Path:
    p = package_root() / PROFILE_DIR
    p.mkdir(parents=True, exist_ok=True)
    return p


def user_profiles_dir() -> Path:
    p = runtime_dir() / "profiles"
    p.mkdir(parents=True, exist_ok=True)
    return p


def profile_payload(settings: Mapping[str, Any], name: str | None = None) -> Dict[str, Any]:
    data = copy.deepcopy(dict(settings))
    normalize_settings(data)
    return {
        "profile_schema_version": PROFILE_SCHEMA_VERSION,
        "app_name": APP_NAME,
        "package_id": PACKAGE_ID,
        "package_version": __version__,
        "revision": REVISION,
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "profile_name": name or str(data.get("profile_name", "rain_profile")),
        "settings": data,
    }


def save_profile(settings: Mapping[str, Any], path: str | Path, name: str | None = None) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(profile_payload(settings, name=name), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_profile(path: str | Path) -> Dict[str, Any]:
    p = Path(path)
    raw = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(raw, Mapping):
        raise ValueError(f"Profile must contain a JSON object: {p}")
    if "settings" in raw and isinstance(raw["settings"], Mapping):
        loaded = raw["settings"]
    else:
        loaded = raw
    settings = default_settings()
    deep_merge(settings, loaded)
    normalize_settings(settings)
    return settings


def autosave_last_session(settings: Mapping[str, Any]) -> Path:
    path = runtime_dir() / "settings" / "last_session.profile.json"
    save_profile(settings, path, name="last_session")
    return path


def load_last_session() -> Dict[str, Any] | None:
    path = runtime_dir() / "settings" / "last_session.profile.json"
    if not path.exists():
        return None
    return load_profile(path)
