# Diagnostics Spec

Diagnostics must inspect and report only.

Required sections:

- app identity
- Python executable/version/platform
- settings load status
- PySide6 status
- pygame status
- internal imports
- launcher policy
- package path/nesting status
- Qt GUI import probe
- prediction probes
- headless smoke summary

Diagnostics must not install packages, create virtual environments, upgrade pip, or alter runtime configuration beyond writing reports.
