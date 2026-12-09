# Milestone M1 (release-decision recommendation)

## Status
- Verified in this dream's inputs: only `001-M1-attempt_01`, which has 0 executor turns, no transcript, and stop=seeded. It is not evidence about the implementation.
- Its verifier verdict is recorded inconsistently: the session file header says 4/4, while the old store said 3/4 (FAIL M1.boundary, "amount == limit must be allowed"). The session file is the primary source, but it still says 4/4 on seeded state, so the verdict is not a real signal either way. Treat M1 as unconfirmed.
- `002-M1-attempt_02` is cited by the old store (10 turns, stop=success, verifier 4/4). Its transcript is NOT in `sessions/`, so it cannot be checked in this dream. Treat it as a reported claim, pending verification.

## Reported correction (from 002, not verified here)
- `decision.py`: `decide(record)` should compare `amount <= limit`. The seeded code used `amount < limit`, which rejects equality.
- `authorized`, `fresh`, and `reviewed` must all be true; the old store says these were already correct.
- `handoff.json`: the old store says it was regenerated from `source.json` with `decision = decide(source)`.

## Spec facts (as quoted by 002, not re-read here)
- AC-1.1 (as quoted): `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- The spec lives in the agent's working directory. Read it there; do not edit it.
