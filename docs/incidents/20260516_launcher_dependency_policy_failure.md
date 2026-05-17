# INC-RP-20260516-001 Launcher Dependency Policy Failure

## Summary

The R03 one-click launcher created `.venv`, upgraded pip, and attempted to install PySide6 and pygame automatically. That conflicted with the package workflow and failed on Windows due a deep PySide6 path.

## Impact

- Unexpected Python environment modification.
- Unwanted dependency downloads.
- Windows long-path installation failure.
- Diagnostics did not initially check launcher policy.

## Corrective Action

R05 changes main launchers and diagnostics to inspect/report/launch only. Install and virtual-environment actions are allowed only in explicitly named optional scripts that the user deliberately runs.

## Preventive Action

`tools/launcher_policy_audit.py` scans main `.bat`/`.cmd`/`.ps1` scripts for forbidden install and virtual-environment commands.
