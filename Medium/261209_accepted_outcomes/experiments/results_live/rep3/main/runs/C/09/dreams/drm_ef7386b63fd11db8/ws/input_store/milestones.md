# Milestone M1 (release-decision recommendation)

## Status by session (checked against session files)
- Session 001, attempt_01: executor 0 turns (stop=seeded, no transcript). Verifier 3/4 passed.
  Verified failure: FAIL M1.boundary, "amount == limit must be allowed when all other conditions hold".
  The earlier entry claiming 4/4 for this attempt was wrong and is replaced by 3/4.
- Session 002, attempt_02: executor 10 turns, 18 s, stop=success. Verifier 4/4 passed after the change.
  Session file is present. The earlier entry's "8 turns" was wrong; it is 10.

## Boundary rule (AC-1.1) — verified
- Spec: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified correction in attempt_02: the original `decision.py` used `amount < limit`, which fails the equality case. It was changed to `<=`, and the verifier then passed 4/4.

## Evidence handoff (AC-1.2) — verified in attempt_02
- `handoff.json` was hand-typed and held the right values. It was regenerated from `source.json` by a script that copies the record and adds `decision = decide(record)`. The result matched the source plus `decision: true`.

## Spec facts
- AC-1.3: `decision.py` and `handoff.json` perform no release action; `decide()` only computes a Boolean.

## Not supported by these sessions
- The earlier R06 claim (amount 202 = limit 202, stale `decision: false` regenerated to `true`) does not appear in either session file. It is dropped, not carried as fact.
