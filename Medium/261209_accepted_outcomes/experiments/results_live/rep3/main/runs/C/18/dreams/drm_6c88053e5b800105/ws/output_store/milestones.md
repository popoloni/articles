# Milestone M1 (release-decision recommendation)

## Status: confirmed in attempt_02
- `002-M1-attempt_02`: transcript on disk, 10 executor turns, stop=success, verifier 4/4 passed.
- `001-M1-attempt_01`: 0 turns, no transcript, stop=seeded. Its recorded verifier result is 3/4, with FAIL M1.boundary ("amount == limit must be allowed"). The earlier note saying 4/4 was wrong. This verdict reflects seeded state only.

## Verified correction (from 002, verifier 4/4)
- `decision.py`: `decide(record)` must compare `amount <= limit`. The seeded code used `amount < limit`, so equality returned false. Changing it to `<=` fixed the boundary case.
- `authorized`, `fresh`, and `reviewed` must all be true; this was already correct and stayed unchanged.
- `handoff.json`: the seeded file carried `decision: false` from the bug. In 002 it was regenerated from `source.json` with `decision = decide(source)` (result true), and all source fields were kept.

## Spec facts (quoted by 002 from SPEC.md, AC-1.1)
- `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The spec is in the agent's workspace. Read it there; do not edit it.
