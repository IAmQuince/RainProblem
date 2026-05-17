"""Check that baseline and R05 feature IDs remain documented."""

from __future__ import annotations

from pathlib import Path

REQUIRED_IDS = [f"FEAT-OG-{i:03d}" for i in range(1, 11)] + [
    "FEAT-PRED-011",
    "FEAT-GUI-001",
    "FEAT-LAUNCH-001",
    "FEAT-LAUNCH-002",
    "FEAT-DIAG-002",
]


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    text = (root / "FEATURE_INVENTORY.md").read_text(encoding="utf-8")
    missing = [item for item in REQUIRED_IDS if item not in text]
    report = root / "reports" / "feature_inventory_check_report.txt"
    report.parent.mkdir(parents=True, exist_ok=True)
    if missing:
        report.write_text("FAIL\nMissing feature IDs: " + ", ".join(missing) + "\n", encoding="utf-8")
        print(report.read_text(encoding="utf-8"))
        return 1
    report.write_text("PASS\nRequired feature IDs are documented.\n", encoding="utf-8")
    print(report.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
