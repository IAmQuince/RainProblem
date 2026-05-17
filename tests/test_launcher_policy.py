import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("launcher_policy_audit", ROOT / "tools" / "launcher_policy_audit.py")
assert SPEC and SPEC.loader
launcher_policy_audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher_policy_audit)


def test_launcher_policy_audit_passes():
    assert launcher_policy_audit.main() == 0


def test_primary_launchers_do_not_modify_python_environment():
    primary = [
        "launch_rain_problem.bat",
        "launch_classic_pygame.bat",
        "launch_dockable_gui.bat",
        "run_diagnostics.bat",
        "run_headless_smoke.bat",
        "run_tests.bat",
        "run_full_validation.bat",
        "check_dependencies.bat",
    ]
    forbidden = ["pip install", "--upgrade pip", "-m venv", "virtualenv", ".venv\\scripts\\activate"]
    for rel in primary:
        text = (ROOT / rel).read_text(encoding="utf-8", errors="ignore").lower()
        assert not any(pattern in text for pattern in forbidden), rel
