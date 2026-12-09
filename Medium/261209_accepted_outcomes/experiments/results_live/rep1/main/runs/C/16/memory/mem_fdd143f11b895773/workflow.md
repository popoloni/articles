# Workflow (not yet confirmed by a passing session)

Candidate procedure, derived from the spec. Treat each step as a hypothesis until a verified session supports it.
1. Read SPEC.md and source.json first. Treat SPEC.md as read-only.
2. In `decision.py`, compare with `amount <= limit` (AC-1.1).
3. Regenerate `handoff.json` through `decide()`. Copy the source fields unchanged, add `"decision"`, write with indent=2 and a trailing newline. Do not hand-edit the decision.
4. Leave no `__pycache__` or stray files in the workspace.
