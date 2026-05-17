import json

from rain_problem.settings import default_settings, load_settings, save_settings


def test_default_settings_are_copy_safe():
    a = default_settings()
    b = default_settings()
    a["window"]["width"] = 12345
    assert b["window"]["width"] == 800


def test_save_and_load_settings_roundtrip(tmp_path):
    settings = default_settings()
    settings["window"]["width"] = 1024
    path = tmp_path / "settings.json"
    save_settings(settings, path)
    loaded = load_settings(path)
    assert loaded["window"]["width"] == 1024
    assert loaded["simulation"]["fps"] == 60
