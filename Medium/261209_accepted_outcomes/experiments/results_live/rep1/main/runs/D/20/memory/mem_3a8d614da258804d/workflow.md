# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Confirm decide() matches AC-1.1: `amount <= limit` and gates on authorized, fresh, reviewed.
- Regenerate handoff.json by script from source.json, not by hand. Run scripts with `python3 -B` so no `__pycache__` is written (as done in sessions/002).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
- Self-checks are not the verifier's verdict. Report the verifier result as the outcome, and say when it is not yet known.
- Delete any scratch script after use, and keep it out of the workspace.
