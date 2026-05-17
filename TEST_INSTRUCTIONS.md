# Test Instructions — Rain Problem R05

From the package root:

```bash
set PYTHONPATH=src
python -m compileall src tests tools
python -m pytest
python tools/run_all_audits.py
python -m rain_problem --headless --frames 300
python -m rain_problem --diagnostics
```

Expected result: all tests and audits pass, and diagnostics write a report into `reports/`.
