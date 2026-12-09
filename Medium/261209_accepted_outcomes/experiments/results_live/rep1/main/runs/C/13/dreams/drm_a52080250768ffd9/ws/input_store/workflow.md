# Workflow

## Verified (attempt_02 passed the verifier 4/4)
- Read SPEC.md and source.json first. Treat SPEC.md as read-only.
- Fix the comparison in `decision.py` to match AC-1.1 (`amount <= limit`).
- Regenerate `handoff.json` by running the source record through `decide()`, copying the source fields verbatim and adding `"decision"`. Do not hand-edit the decision value.
- Check the boundary (amount == limit returns True, limit - 1 returns False) and that each required flag set to False blocks the decision.
- Remove any `__pycache__` created by your own imports before finishing.
