# Pitfalls (only where a verifier verdict is on record)

## Boundary comparison (verified correction)
- attempt_01 verifier: 6/7, FAIL M1.boundary (amount == limit must be allowed).
- attempt_02 transcript: `decide()` used strict `amount < limit`; it was changed to `amount <= limit`. Verifier then 7/7 passed.
- Always use `<=` for the amount-vs-limit check.

## Handoff values (verified approach)
- Do not hand-edit `handoff.json`. attempt_02 regenerated it from `source.json` through `decide()` and wrote it with `indent=2` plus a trailing newline.

## Warnings
- A 0-turn seeded run (attempt_01) shows no agent work, so its verifier result is not evidence that code was fixed.
- The executor's own inline checks and success self-reports are not the pass signal. attempt_02 reported success without running the verifier. Only the verifier verdict counts.

## Retracted (contradicted by session transcripts)
- "decide() omitted `fresh`" is wrong. attempt_02 shows all four checks present; the defect was `<`.
- "handoff version 2 vs 3" is wrong. Source and handoff both show version 4 in attempt_02; the only stale field was `decision`, and that was not reproduced in the sessions on hand.
