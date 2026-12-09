# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Fix the function, then regenerate handoff.json by script from source.json (verified in attempt_02).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
- Importing decision.py creates `__pycache__`; attempt_02 removed it as scratch output. Harmless cleanup, not a verified requirement.
