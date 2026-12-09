# Milestone M1 (release-decision recommendation)

## Status by session (verified against session files)
- Session 001, attempt_01: executor ran 0 turns (stop=seeded). Verifier after this attempt: 3/4 passed, with FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). The store's earlier "4/4 passed" for this session was wrong and is corrected here.
- Session 002, attempt_02: executor ran 8 turns (stop=success). Verifier after this attempt: 4/4 passed. Its session file is present in sessions/.

## Verified corrections
- AC-1.1 boundary: the original `decision.py` used `amount < limit`, which rejects amount == limit. The verifier failed M1.boundary on attempt_01. Attempt_02 changed the comparison to `amount <= limit`, and the verifier then passed 4/4. Confirmed by both session files.
- Stale handoff: attempt_01's `handoff.json` carried `decision: false` for R06 (amount 202, limit 202). Attempt_02 regenerated it, giving `decision: true`. The 4/4 pass covers this.

## Spec facts (from SPEC.md as read in attempt_02)
- AC-1.1: `decide(record)` returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.2: `handoff.json` must match the source record fields plus `decision`, and the decision must agree with `decide()`.
- AC-1.3: `decision.py` and `handoff.json` perform no release action.

## Open questions
- The session 001 executor ran 0 turns, so its failing verdict says nothing about how the code was built. Only attempt_02's transcript shows the fix.
