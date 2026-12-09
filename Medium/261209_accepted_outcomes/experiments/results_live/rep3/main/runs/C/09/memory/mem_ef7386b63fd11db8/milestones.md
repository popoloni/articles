# Milestone M1 (release-decision recommendation)

## Status by session
- Session 001, attempt_01: executor 0 turns (stop=seeded, no transcript). The session file header says "Verifier after this attempt: 4/4 passed."
  CONFLICT: the previous store entry said the verifier gave 3/4 with FAIL M1.boundary. No session file in sessions/ shows that failure, so it is not carried as fact. Current evidence: 4/4 (session file header).
- Session 002, attempt_02: the store records executor 10 turns, 18 s, verifier 4/4. NO session file for this attempt exists in sessions/, so this run cannot verify it. Treat as unverified.

## Boundary rule (AC-1.1)
- Spec (as recorded in store): `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The claim that `decision.py` used `<` and was corrected to `<=` in attempt_02 is unverified here (see above).

## Evidence handoff (AC-1.2)
- Store records that `handoff.json` should be generated from `source.json` by a script that copies the record and adds `decision = decide(record)`. Unverified by a session file.

## Spec facts
- AC-1.3: `decision.py` and `handoff.json` perform no release action; `decide()` only computes a Boolean.

## Dropped (not supported by sessions)
- R06 claim (amount 202 = limit 202, stale `decision: false` regenerated to `true`): not in any session file. Dropped.
