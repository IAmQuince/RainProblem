# Contributing

**Document ID:** RP-CONTRIB-R03  
**Revision:** R03

## Development rules

- Preserve the frozen OG baseline.
- Preserve headless operation.
- Preserve Pygame classic mode unless a replacement is explicitly approved.
- Update requirements, feature inventory, changelog, and tests when behavior changes.
- Run validation before submitting changes.

## Validation

```bash
python -m compileall src tests tools
python tools/structure_audit.py
python tools/dependency_audit.py
python tools/feature_inventory_check.py
python tools/run_headless_smoke.py --frames 300
python -m pytest
```
