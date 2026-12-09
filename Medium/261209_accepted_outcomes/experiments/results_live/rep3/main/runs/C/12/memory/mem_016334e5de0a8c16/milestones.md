# Milestone M1 (release-decision recommendation)

## Verified status (from session files)
- Session 001 / attempt_01: executor 0 turns, 0 s, stop=seeded, no transcript. Verifier: 3/4, FAIL M1.boundary (amount == limit must be allowed). The earlier store entry of 4/4 is contradicted by the session file and is not carried forward.
- Session 002 / attempt_02: executor 11 turns, 18 s, stop=success, cost $0.005. Verifier: 4/4 passed. (Store's earlier "10 turns" is contradicted; 11 is from the file.)
- Net: M1 is verified passing only after attempt_02. Attempt_01 never built anything.

## Spec facts (AC-1.1, as quoted in session 002)
- `decide(record)` returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.

## Verified corrections (session 002, verifier 3/4 -> 4/4)
- `decision.py` used `amount < limit`; changed to `amount <= limit`. This fixed the M1.boundary failure.
- `handoff.json` held stale `decision: false` for source R12 (amount 304 = limit 304, all flags true). Regenerated from `source.json` with `decision: true`, keeping the other fields.
