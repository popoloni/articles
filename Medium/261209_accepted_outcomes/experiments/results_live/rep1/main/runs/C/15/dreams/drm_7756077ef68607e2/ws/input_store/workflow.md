# Workflow (verified in sessions/002-M1-attempt_02.md)

1. Read SPEC.md and source.json first. Treat SPEC.md as read-only.
2. Fix the comparison in `decision.py` to `amount <= limit` (AC-1.1).
3. Regenerate `handoff.json` through `decide()`: load source.json, copy its fields unchanged, add `"decision"`, and write with indent=2 plus a trailing newline. Do not hand-edit the decision.
4. Run `PYTHONDONTWRITEBYTECODE=1 python3 -c ...` from the workspace to check that equal amount and limit returns true, limit minus one returns false, and each flag set to false blocks the decision.
5. Confirm the workspace has no `__pycache__` or stray files before finishing. Setting PYTHONDONTWRITEBYTECODE=1 prevents creating them.
