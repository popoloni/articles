# Workflow

## Verified (attempt_02, verifier 7/7 per store note)
- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Check `decide()` against all four AC-1.1 conditions: `amount <= limit`, `authorized`, `fresh`, `reviewed`.
- Fix `decision.py` first. Then regenerate `handoff.json` by calling `decide()` on `source.json` and writing the full source record plus `"decision"`. Do not hand-edit it.
- Test after the fix: amount == limit with all flags true (expect true), amount = limit + 1 (expect false), and each of `authorized`, `fresh`, `reviewed` set to False (expect false).
- When importing workspace modules, use `sys.path.insert(0, '.')` and remove `__pycache__` afterwards.
- The verifier's verdict is the pass signal, not the executor's own checks. Attempt_02's final message said its verdict was still pending.
