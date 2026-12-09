# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, no transcript recorded.
- Verdict conflict: the session file header says "7/7 passed"; the earlier store note says 6/7 with FAIL M1.boundary (amount == limit must be allowed). Unresolved; neither claim is backed by a transcript.
- The boundary failure is consistent with the spec and the later fix, so it is the working understanding.

## M1, attempt_02 (referenced as sessions/002-M1-attempt_02.md; file not present in sessions/)
- Executor: 11 turns, 15 s, stop=success.
- Found `decide()` using `<`, changed it to `<=`, regenerated handoff.json from source.json.
- Verifier verdict: 7/7 passed (as reported in the store; transcript not available here).

## Trajectory
- attempt_01 is recorded as failing the boundary; attempt_02 fixed it. The boundary check is the one that recurs.
