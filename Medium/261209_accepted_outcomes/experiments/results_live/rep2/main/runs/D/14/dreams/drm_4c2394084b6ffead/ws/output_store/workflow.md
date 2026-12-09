# Workflow (verified in attempt_02, verifier 7/7)

- Read the spec, `source.json`, `decision.py`, and `handoff.json` in the workspace before editing.
- Fix the amount comparison in `decision.py` to `amount <= limit`. Leave the other three flag checks unchanged.
- Regenerate `handoff.json` by calling `decide()` on `source.json` and writing the full record plus `"decision"`. Do not hand-edit it. attempt_02 used `python3 -B` so no `__pycache__` is written, with `sys.path.insert(0, '.')` for the import.
- Spot-check boundary cases: amount == limit with all flags true returns True; amount = limit + 1 returns False; a single flag set to False returns False.
- Pass signal: the verifier verdict, not the executor's own checks.
