# Workflow (M1)

- Read SPEC.md and the source record first. Check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier. Verified: attempt_01 failed M1.boundary (3/4); attempt_02 fixed `<` to `<=` and passed 4/4.
- Regenerate derived deliverables (`handoff.json`) by calling the fixed function, not by hand-copying. Then confirm the source fields still match `source.json`. Verified in attempt_02.
- Pre-report checks that attempt_02 ran in memory (verified output): amount == limit with all flags true returns True; amount == limit + 1 returns False; fresh=False, authorized=False, and reviewed=False each return False.
- Import checks create `__pycache__`. Remove it so only the deliverables remain.
- Report which checks were run and which were not. The hidden verifier was not run by the agent; its verdict is known only from the verifier result after the attempt.
