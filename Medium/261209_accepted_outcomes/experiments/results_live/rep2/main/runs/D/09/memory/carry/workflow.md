# Workflow

## Verified (attempt_02, verifier 7/7)
- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Fix `decision.py` first, then regenerate `handoff.json` from `source.json` by calling `decide()`, rather than hand-editing it.
- After the fix, test the boundary (amount == limit with all flags true), one step above it (amount = limit + 1, expected false), and each flag set to False.
- The verifier's verdict is the pass signal, not the executor's own checks.
- When importing workspace modules, use `sys.path.insert(0, '.')` and remove `__pycache__` afterwards.
