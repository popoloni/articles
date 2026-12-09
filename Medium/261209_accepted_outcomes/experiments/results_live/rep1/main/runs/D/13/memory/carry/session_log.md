# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, no transcript recorded.
- Verifier verdict in the file: 6/7 passed. FAIL M1.boundary (amount == limit must be allowed).
- Earlier store notes claiming 7/7, 6/7 with evidence FAILs, or 5/7 are not supported by the file. Dropped.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 11 turns, 15 s, stop=success.
- Found `decide()` using `<`, changed it to `<=`, regenerated handoff.json from source.json.
- Verifier verdict in the file: 7/7 passed.

## Trajectory
- attempt_01 failed on the boundary; attempt_02 fixed it and passed 7/7. The boundary check is the one that recurs.
