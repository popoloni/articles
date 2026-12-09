# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, 0 s, stop=seeded, cost $0.000. No transcript.
- Verifier: 6/7 passed. FAIL M1.boundary (amount == limit must be allowed).

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 11 turns, 15 s, stop=success, cost $0.004.
- Fixed decision.py `<` to `<=`, regenerated handoff.json by script, ran boundary checks.
- Verifier: 7/7 passed. This is the verified state of M1.

## Dropped from the store
- Earlier entries claiming an attempt_02 with 10 turns, a 7/7 verdict on attempt_01, and a R18 handoff with `decision: false` are not supported by any session file. They were removed.
