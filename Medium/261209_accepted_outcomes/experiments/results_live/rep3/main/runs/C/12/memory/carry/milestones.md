# Milestone M1 (release-decision recommendation)

## Verified status (session files only)
- Session 001, attempt_01: executor 0 turns, 0 s, stop=seeded, cost $0.000, no transcript. Verifier after this attempt: 4/4 passed.
- A 0-turn run with a 4/4 verdict shows no work was done. Treat the verdict as non-evidence of implementation; check the artifacts themselves.
- Session 002 / attempt_02: no session file exists. Its prior store record (10 turns, 18 s, 4/4) is unverified and not carried as fact.
- Earlier store claim of 3/4 with FAIL M1.boundary is contradicted by the session file and is not carried forward.

## Spec facts (AC as recorded in store)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.3: `decision.py` and `handoff.json` perform no release action; `decide()` only computes a Boolean.

## Dropped (no session evidence)
- Claim that `decision.py` was corrected from `<` to `<=`: no session file; not a confirmed correction.
- Handoff generation (`handoff.json` from `source.json` with `decision = decide(record)`): store-only, unverified.
- R06 claim (amount 202 = limit 202, stale `decision: false` regenerated to `true`): not in any session file.
