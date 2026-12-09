# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, 0 s, stop=seeded, cost $0.000. No transcript.
- Verifier: conflicting counts. Session file: 6/7 with FAIL M1.evidence_fidelity. Session log: 5/7 with FAIL M1.evidence_fields and FAIL M1.evidence_fidelity.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: session file says 10 turns, 14 s, $0.004. Session log says 13 turns, 22 s, $0.006. Unresolved.
- Fixed the missing `fresh` gate in decide(); regenerated handoff.json by script from source.json (it had been stale at version 3); ran boundary checks.
- Verifier: 7/7 passed. This is the verified state of M1.

## Cross-session pattern
- Both attempts' verifier failures came from the same two places: decide() gates and handoff drift from source.json. Check both every time.

## Dropped from the store
- Unsupported claims removed: an 11-turn / $0.004 figure, a 6/7 boundary failure in attempt_01, a `<` to `<=` fix, an R18/R20 handoff example, and an R21 example.
