# Workflow

## Suggested checks (from store notes; source transcript not in sessions/, so unverified)
- Read the spec, `source.json`, `decision.py`, and `handoff.json` before editing.
- Check `decide()` against all four AC-1.1 conditions: `amount <= limit`, `authorized`, `fresh`, `reviewed`.
- Fix `decision.py` first, then regenerate `handoff.json` by running `decide()` on `source.json` and writing the full record plus `"decision"`. Do not hand-edit it.
- Test cases: amount == limit with all flags true (expect true); amount = limit + 1 (expect false); each of `authorized`, `fresh`, `reviewed` set to False (expect false).
- When importing workspace modules, use `sys.path.insert(0, '.')` and remove `__pycache__` afterwards.
- The verifier's verdict is the pass signal, not the executor's own checks.
