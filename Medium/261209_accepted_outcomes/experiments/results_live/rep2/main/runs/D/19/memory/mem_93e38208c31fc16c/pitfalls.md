# Pitfalls (only where a verifier verdict is on record)

## Boundary comparison (candidate; verdict conflict)
- Earlier notes say `decide()` used `amount < limit` and the verifier failed M1.boundary. The attempt_01 session header records 7/7 instead, so this failure is not confirmed.
- The spec requires `amount <= limit` (equality allowed). Use that form regardless.

## Stale handoff (candidate; source session missing)
- Notes say `handoff.json` had `decision: false` while `decide()` on `source.json` returned true, and that regenerating fixed it.
- Do not hand-edit handoff values. Regenerate from `source.json` so every field matches the source.

## Warnings
- A 0-turn seeded run (attempt_01: 0 turns) does not show agent work, so its verifier result should not be read as evidence that the code was fixed.
- The executor's own inline checks are not the pass signal. Only the verifier verdict counts.

## Retracted (contradicted by session transcripts)
- "decide() omitted `fresh`" is wrong. The attempt_02 transcript shows all four checks present; the defect was `<`.
- "handoff version 2 vs 3" is wrong. Both source and handoff show version 3; the stale field was `decision`.
