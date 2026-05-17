# Acceptance Test Plan

**Document ID:** RP-ACCEPT-R03  
**Revision:** R03

The root `ACCEPTANCE_TEST_PLAN.md` is the current authoritative acceptance plan.

Minimum automated acceptance:

```bash
python -m compileall src tests tools
python tools/structure_audit.py
python tools/dependency_audit.py
python tools/feature_inventory_check.py
python tools/run_headless_smoke.py --frames 300
python -m pytest
```

Manual acceptance includes launching the Qt GUI with `launch_rain_problem.bat`, confirming dock movement, and checking that the moving-front-face prediction issue is resolved.
