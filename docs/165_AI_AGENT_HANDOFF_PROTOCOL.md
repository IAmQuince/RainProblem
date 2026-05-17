# AI Agent Handoff Protocol

## Handoff inputs

An AI agent continuing this project should first inspect:

1. README.md
2. WORKPLAN_CURRENT_RUN.md
3. CHANGELOG.md
4. REQUIREMENTS_TRACEABILITY_MATRIX.md
5. docs/070_PREDICTION_ALGORITHM_SPEC.md
6. tests/test_prediction.py
7. reports/validation_summary.txt

## Non-regression rules

- Do not modify the frozen OG baseline.
- Do not remove Pygame classic mode.
- Do not remove headless operation.
- Do not change public CLI flags without updating docs and tests.
- Do not weaken the swept interval predictor without adding a documented replacement.

## Required output for future runs

- Updated package ID/revision/version.
- Updated changelog.
- Updated requirements traceability.
- Updated acceptance report.
- Zip package with validation reports.
