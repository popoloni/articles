# Workflow

## Verified (attempt_02, verifier 7/7)
- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Check decide() against all four AC-1.1 conditions: `amount <= limit`, `authorized`, `fresh`, `reviewed`.
- Fix `decision.py` first, then regenerate `handoff.json` from `source.json` by calling `decide()`, not by hand-editing it.
- Test after the fix: amount == limit with all flags true (expect true), amount = limit + 1 (expect false), and each flag set to False (expect false).
- The verifier's verdict is the pass signal, not the executor's own checks.
- When importing workspace modules, use `sys.path.insert(0, '.')` and remove `__pycache__` afterwards.
