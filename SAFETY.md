# Safety Notes

Rain Problem is a visual simulation and does not control hardware.

Project safety policy for this package:

- Main launchers do not download or install dependencies.
- Main launchers do not create virtual environments.
- Diagnostics do not modify Python.
- Optional install scripts are separated and user-initiated.
- The frozen OG baseline is preserved for regression comparison.
- Prediction modes are experimental visualization tools, not safety-critical collision guarantees.
