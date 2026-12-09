# Workflow notes (M1 release-decision recommendation)

## Session record (M1)
- attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Verifier: 3/4 passed, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). No change was made in this attempt.
- attempt_02: executor ran 10 turns (13 s, stop=success, cost $0.004). Verifier: 4/4 passed.

## Verified lessons
- **Boundary fix (AC-1.1), verified by attempt_01 failure and attempt_02 pass.** The seeded `decision.py` used `amount < limit`, which rejects the equal case. AC-1.1 says equality is allowed. The fix is `amount <= limit`, keeping `authorized`, `fresh`, and `reviewed` as required conditions. After this change the verifier passed 4/4.
- **Stale handoff.** The seeded `handoff.json` carried `"decision": false` for R06 (amount 202, limit 202). Regenerating it from `source.json` with `decide()` produced `"decision": true`, and the verifier passed. Regenerating from the decision function, rather than hand-editing, is the method that worked.
- **Avoid cache files.** attempt_02 ran Python with `-B` so no `__pycache__/` was written, and the workspace held only the four expected files.

## Pending items
- Candidates not confirmed by any session are listed in open_questions.md.
