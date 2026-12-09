# Pitfalls (only where a verifier verdict is on record)

## Boundary comparison (verified)
- `decide()` used `amount < limit`. Verifier failed M1.boundary (attempt_01, 6/7).
- Correct form is `amount <= limit`. Verifier 7/7 after this change (attempt_02).

## Stale handoff (verified)
- `handoff.json` had `decision: false` while `decide()` on `source.json` returns true. Regenerating fixed it (attempt_02, 7/7).
- Do not hand-edit handoff values. Regenerate from `source.json` so every field matches the source.

## Warnings
- A 0-turn seeded run is not a pass (attempt_01: 0 turns, 6/7).
- The executor's own checks are not the pass signal. attempt_02's inline checks passed, but the verifier verdict is what counts.

## Retracted (contradicted by session transcripts)
- "decide() omitted `fresh`" is wrong. The attempt_02 transcript shows all four checks present; the defect was `<`.
- "handoff version 2 vs 3" is wrong. Both source and handoff show version 3; the stale field was `decision`.
