# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Confirm decide() uses `<=` for amount vs limit and gates on authorized, fresh, reviewed.
- Regenerate handoff.json by script from source.json, not by hand. attempt_02 did this with a python3 -c script.
- Run scripts with `python3 -B` so no `__pycache__` is written (used in attempt_02).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
- Self-checks are not the verifier's verdict. Report the verifier result as the outcome, and say when it is not yet known. attempt_02 reported its own checks as passing and the verifier as not yet run.
