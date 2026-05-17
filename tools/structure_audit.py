"""Package structure audit."""

from __future__ import annotations

from pathlib import Path

REQUIRED = [
    "README.md",
    "README_START_HERE.md",
    "RUN_INSTRUCTIONS.md",
    "TEST_INSTRUCTIONS.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "LICENSE",
    "NOTICE.md",
    "SECURITY.md",
    "SAFETY.md",
    "SUPPORT.md",
    "CITATION.cff",
    "CHANGELOG.md",
    "KNOWN_LIMITATIONS.md",
    "FEATURE_INVENTORY.md",
    "ACCEPTANCE_TEST_PLAN.md",
    "REQUIREMENTS_TRACEABILITY_MATRIX.md",
    "PACKAGE_MANIFEST.md",
    "WORKPLAN_CURRENT_RUN.md",
    "pyproject.toml",
    ".editorconfig",
    ".gitignore",
    ".gitattributes",
    "config/default_settings.json",
    "config/package_metadata.json",
    "prototype/frozen_baseline/20260516_00_rain-problem_og_baseline.py",
    "src/rain_problem/__main__.py",
    "src/rain_problem/app.py",
    "src/rain_problem/prediction.py",
    "src/rain_problem/qt_gui.py",
    "tests/test_smoke.py",
    "tests/test_prediction.py",
    "tools/diagnostic_harness.py",
    "tools/windows_entry.py",
    "tools/check_dependencies.py",
    "tools/launcher_policy_audit.py",
    "tools/secret_scan_lite.py",
    "tools/requirements_trace_audit.py",
    "tools/repo_health_audit.py",
    "tools/archive_name_audit.py",
    "tools/run_all_audits.py",
    "launch_dockable_gui.bat",
    "check_dependencies.bat",
    "optional_install_user_dependencies.bat",
    ".github/workflows/ci.yml",
    ".github/workflows/package_audit.yml",
    ".github/workflows/release_dry_run.yml",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/dependabot.yml",
]


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    missing = [p for p in REQUIRED if not (root / p).exists()]
    report = root / "reports" / "package_structure_audit_report.txt"
    report.parent.mkdir(parents=True, exist_ok=True)
    if missing:
        report.write_text("FAIL\nMissing:\n" + "\n".join(missing) + "\n", encoding="utf-8")
        print(report.read_text(encoding="utf-8"))
        return 1
    report.write_text("PASS\nRequired package files are present.\n", encoding="utf-8")
    print(report.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
