# Pitfalls (only where a verifier verdict or session transcript is on record)

## Missing `fresh` check in decide() (verified correction, attempt_02)
- Transcript: the starting `decide()` checked `amount <= limit`, `authorized`, and `reviewed`, but ignored `fresh`.
- Fix: `decide()` now also checks `fresh`. Verifier verdict after attempt_02: 7/7 passed.
- `reviewed` was already present in the starting code.

## Stale handoff.json (verified, attempt_02)
- Starting `handoff.json` said `version: 3` and had no `fresh` field. `source.json` had `version: 4` and `fresh: true`.
- Do not hand-edit `handoff.json`. Regenerate it from `source.json` through `decide()` (see workflow.md).

## Evidence handoff failures (verified verdict, attempt_01)
- FAIL M1.evidence_fidelity: stale or missing evidence. Preserve the current source record exactly.

## Boundary comparison
- AC-1.1 allows equality (`amount <= limit`). The starting code already used `<=`, so `<` is not a defect on record.

## Warnings
- A 0-turn seeded run (attempt_01) does no code work, so its verdict is not evidence that code was fixed.
- Executor self-reports of success are not the pass signal. attempt_02 reported success without running the verifier. Only the verifier verdict counts.
