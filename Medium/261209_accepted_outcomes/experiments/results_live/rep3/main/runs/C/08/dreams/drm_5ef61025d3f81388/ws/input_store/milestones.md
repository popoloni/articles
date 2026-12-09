# Milestone M1 (release-decision recommendation)

## Status by session
- Session 001, attempt_01: session file shows executor 0 turns (stop=seeded, no transcript) and verifier 4/4 passed.
  CONFLICT: the prior store entry said 3/4 with FAIL M1.boundary. The session file does not show that failure, so the 3/4 claim is unverified and is not carried forward as fact.
- Session 002, attempt_02: the store says executor 8 turns (stop=success) and verifier 4/4 passed. Its session file is NOT present in sessions/ (only 001 exists), so this is unverified here.

## Boundary rule (AC-1.1) — status: unverified
- Spec (as recorded): `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Store claims the original `decision.py` used `amount < limit` and that attempt_02 changed it to `<=`. No session transcript in this store shows that change, so treat it as a claim to re-check against the code, not a confirmed correction.
- Stale handoff claim (R06, amount 202 = limit 202, `decision: false` regenerated to `true`): also unverified by the available session files.

## Spec facts
- AC-1.2: `handoff.json` must match the source record fields plus `decision`, and `decision` must agree with `decide()`.
- AC-1.3: `decision.py` and `handoff.json` perform no release action.

## Open questions
- Whether attempt_02 really changed the comparison to `<=`, and whether its verifier run passed 4/4. Needs the attempt_02 session file.
- The 0-turn executor run in session 001 says nothing about how code was built.
