# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, no tool transcript.
- Verifier: 6/7 passed, FAIL M1.boundary (strict inclusive-boundary failure).
- Earlier notes claiming a 7/7 header, an M1.evidence_fidelity failure, or a dropped "FAIL M1.boundary" are contradicted by the session file. Discarded.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 10 turns, stop=success. Changed decide() from `<` to `<=`. Regenerated handoff.json by script from source.json.
- Self-checks passed (boundary, failure cases, handoff comparison). Verifier: 7/7 passed.

## Trajectory
- attempt_01: 6/7, boundary bug. attempt_02: 7/7 after the `<=` fix and handoff regeneration.
