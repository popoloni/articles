# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, 0 s, stop=seeded, cost $0.000. No transcript.
- Verifier: session file header says 7/7 passed. The prior session log said 5/7 (FAIL M1.evidence_fields, FAIL M1.evidence_fidelity). Unresolved; check verifier output.

## M1, attempt_02 (prior store only; sessions/002 not in this dream's input)
- Fixed the missing `fresh` gate in decide(); regenerated handoff.json by script from source.json (it had been stale at version 3); ran boundary checks.
- Verifier: 7/7 passed, as recorded in the prior store. Turn/cost figures conflict between sources and are not recorded.

## Cross-session pattern
- Verifier failures in both attempts came from decide() gates and handoff drift from source.json.

## Dropped
- Unsupported claims removed: turn/cost figures, a 6/7 boundary failure, a `<` to `<=` fix, and the R18/R20/R21 handoff examples.
