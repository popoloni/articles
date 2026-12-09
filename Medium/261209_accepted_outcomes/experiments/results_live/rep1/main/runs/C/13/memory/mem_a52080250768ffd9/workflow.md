# Workflow

## Reported steps (from attempt_02 per the store; transcript not present, so unconfirmed)
- Read SPEC.md and source.json first. Treat SPEC.md as read-only.
- Fix the comparison in `decision.py` to match AC-1.1 (`amount <= limit`).
- Regenerate `handoff.json` by running the source record through `decide()`, copying the source fields verbatim and adding `"decision"`. Do not hand-edit the decision value.
- Check the boundary (amount == limit returns true, limit - 1 returns false) and that each required flag set to false blocks the decision.
- Remove any `__pycache__` created by your own imports before finishing.

## Verification habit
- Check a verifier verdict against the transcript before recording it as a result.
