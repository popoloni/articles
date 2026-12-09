# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Fix the function, then regenerate handoff.json by script from source.json (verified in attempt_02).
- Run scripts with `python3 -B` so no `__pycache__` is written (attempt_02 did this).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
