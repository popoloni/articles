# Pitfalls (verified)

## Decision function (verified in attempt_02, verifier 7/7)
- At the start of attempt_02, `decide()` used `amount <= limit`, `authorized`, and `reviewed`, but omitted `fresh`. The fix was adding `fresh` to the same `and` expression.
- Corrected: the earlier note said `reviewed` was missing. The session transcript shows `reviewed` present and `fresh` missing.
- Keep the `<=` comparison. The sessions give no evidence that the limit comparison is the bug.

## Handoff (verified by verifier verdicts)
- At the start of attempt_02, `handoff.json` was stale: `version` 2 while `source.json` had `version` 3. Its other fields were present.
- Corrected: the earlier note said `fresh` was missing from the handoff. The transcript shows it present.
- Do not hand-edit handoff values. Regenerate from `source.json` so every field matches the source exactly.

## Warnings
- A seeded 0-turn run is not a pass (attempt_01, verifier 6/7, FAIL M1.evidence_fidelity).
- The executor's own checks are not the pass signal. attempt_02 did not run the verifier itself; its pass came from the verifier verdict.
