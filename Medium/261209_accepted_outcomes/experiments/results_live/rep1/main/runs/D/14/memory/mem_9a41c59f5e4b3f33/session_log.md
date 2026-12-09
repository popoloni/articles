# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, 0 s, no tool transcript.
- Verifier verdict: 6/7 passed. FAIL M1.boundary (amount == limit must be allowed).
- Earlier "7/7" note is superseded by the session file.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 6 turns, 10 s, stop=success, cost $0.003.
- Changed `decide()` from `<` to `<=`, regenerated handoff.json from source.json by script.
- Self-checks: boundary and failure cases pass; handoff matches source with `decision` added.
- Verifier verdict: 7/7 passed.

## Trajectory
- attempt_01 failed the boundary check; attempt_02 fixed it and passed 7/7. The inclusive boundary is the recurring check.
