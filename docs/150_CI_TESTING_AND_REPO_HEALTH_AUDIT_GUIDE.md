# CI Testing and Repository Health Audit Guide

The CI path should remain display-independent.

Recommended checks:

```bash
python -m pip install -e ".[dev]"
python -m compileall src tests tools
python tools/structure_audit.py
python tools/dependency_audit.py
python tools/feature_inventory_check.py
python tools/run_headless_smoke.py --frames 300
python -m pytest
```

GUI launch should be treated as a manual or display-enabled runner check because PySide6/Pygame windows depend on local display services.
