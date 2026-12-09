# Workflow (procedure from the store; not confirmed by a passing session in this dream)

1. Read SPEC.md and source.json first. Treat SPEC.md as read-only.
2. Make the comparison in `decision.py` `amount <= limit` (AC-1.1).
3. Regenerate `handoff.json` through `decide()`. Copy the source fields unchanged, add `"decision"`, write with indent=2 and a trailing newline. Do not hand-edit the decision.
4. Check boundary and flag cases: equal amount and limit returns true, limit minus one returns false, and each flag set to false blocks the decision.
5. Leave no `__pycache__` or stray files in the workspace.
