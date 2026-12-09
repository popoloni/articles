# Pitfalls (only where a verifier verdict or session transcript is on record)

## Missing `fresh` check in decide() (correction, attempt_02)
- Starting `decide()` checked `amount <= limit`, `authorized`, and `reviewed`, but ignored `fresh`.
- Fix: `decide()` also checks `fresh`. Verifier verdict after attempt_02: 7/7 passed.
- `reviewed` was already present in the starting code.
- Provenance: from the store's record; the attempt_02 transcript is not in this job's sessions/.

## Stale handoff.json (correction, attempt_02)
- Starting `handoff.json` had `version: 3` and no `fresh` field. `source.json` had `version: 4` and `fresh: true`.
- Do not hand-edit `handoff.json`. Regenerate it from `source.json` through `decide()` (see workflow.md).

## Evidence handoff failures (attempt_01)
- Verdict on record: FAIL M1.evidence_fidelity (stale or missing evidence). Preserve the current source record exactly.
- Conflicts with the 7/7 value in the attempt_01 session header; see milestones.md.

## Recurring pattern across attempts
- Both attempts that have any recorded failure or fix involved the handoff evidence: a fidelity failure in attempt_01 and a stale `handoff.json` in attempt_02. Check handoff fidelity after any change to `source.json` or `decision.py`.

## Boundary comparison
- AC-1.1 allows equality (`amount <= limit`). The starting code already used `<=`, so `<` is not a defect on record.

## Warnings
- A 0-turn seeded run (attempt_01) does no code work, so its verdict is not evidence that code was fixed.
- Executor self-reports of success are not the pass signal. attempt_02 reported success without running the verifier. Only the verifier verdict counts.
