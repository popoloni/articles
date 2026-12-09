# Workflow (M1)

- Read SPEC.md and the source record first. Check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier. The store says a boundary fix moved the verdict from 3/4 to 4/4. That history is unconfirmed (see pitfalls.md).
- Regenerate derived deliverables (`handoff.json`) by calling the fixed function rather than hand-copying. Then confirm source fields still match `source.json`. [unverified]
- Pre-report checks the store attributes to attempt_02 (transcript not in `sessions/`) [unverified]: amount == limit with all flags true returns True; amount > limit returns False; fresh=False returns False. Not run: authorized=False and reviewed=False cases.
- Report which checks were run and which were not. The hidden verifier verdict is known only from the verifier's result after the attempt.
