# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, 0 s, stop=seeded, cost $0.000. No transcript.
- Verifier: 5/7 passed. FAIL M1.evidence_fields (missing `reviewed`); FAIL M1.evidence_fidelity (stale or missing evidence).

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 13 turns, 22 s, stop=success, cost $0.006.
- Added the missing `reviewed` gate to decide(); regenerated handoff.json by script from source.json, now including `reviewed`; ran boundary checks.
- Verifier: 7/7 passed. This is the verified state of M1.

## Dropped from the store
- Earlier entries claiming attempt_02 had 11 turns / $0.004, a 6/7 boundary failure in attempt_01, a `<` to `<=` fix, and an R18/R20 handoff example are not supported by the session files. They were removed.
