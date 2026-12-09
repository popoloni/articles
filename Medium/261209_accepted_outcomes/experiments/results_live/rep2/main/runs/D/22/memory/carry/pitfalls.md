# Pitfalls (only where a verifier verdict or session transcript is on record)

## Missing `reviewed` check (verified correction)
- attempt_02 transcript: `decide()` checked `amount <= limit`, `authorized`, `fresh` but ignored `reviewed`. `handoff.json` also omitted `reviewed`, though `source.json` has it.
- Fix applied: `decide()` now includes `reviewed`; handoff regenerated. Verifier header for attempt_02: 7/7 passed.

## Evidence handoff (verified verdicts, attempt_01)
- FAIL M1.evidence_fields: copy all obligations, including `reviewed`.
- FAIL M1.evidence_fidelity: preserve the current source record exactly.

## Handoff generation (verified approach)
- Do not hand-edit `handoff.json`. attempt_02 regenerated it from `source.json` through `decide()`, with `indent=2` and a trailing newline.

## Boundary comparison
- AC-1.1 in the spec allows equality (`amount <= limit`). The attempt_02 transcript shows `<=` already in place before the fix, so the earlier claim that `<` was the defect is contradicted by the session and withdrawn.

## Retracted
- "decide() omitted `fresh`": wrong; `fresh` was present. The verified defect was the missing `reviewed` check.
- "handoff version 2 vs 3": wrong; both source and handoff show version 4.
- "attempt_01 verifier 6/7, FAIL M1.boundary": not in the session record; the recorded verdict is 5/7 (see milestones.md).

## Warnings
- A 0-turn seeded run (attempt_01) shows no agent work, so its verdict is not evidence that code was fixed.
- Executor self-reports of success are not the pass signal. attempt_02 reported success without running the verifier. Only the verifier verdict counts.
