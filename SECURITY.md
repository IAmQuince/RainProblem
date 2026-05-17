# Security Policy

## Dependency policy

Main launchers and diagnostics are inspection/launch tools only. They do not call pip, upgrade pip, download packages, create virtual environments, or alter Python environments.

Optional install scripts are clearly named with the `optional_` prefix and display a warning before modifying an environment.

## Reporting

For unexpected environment modification, launcher failure, path-length problems, or dependency confusion, run `run_diagnostics.bat` and include the generated diagnostic report.
