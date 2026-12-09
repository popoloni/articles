# Pitfalls (verified)

## Decision function (verified in attempt_02)
- At the start of attempt_02, `decide()` already used `amount <= limit` but omitted the `reviewed` check. Adding `reviewed` to the same `and` expression was the fix needed.
- Do not assume the limit comparison is the bug. The earlier note that attempt_01 used `<` and failed M1.boundary has no support in the session file and was dropped.

## Handoff (verified by verifier verdicts)
- `handoff.json` was missing `reviewed` at the start of attempt_02. The verifier's evidence checks require every source field, copied exactly.
- Hand-typed handoff values go stale. Regenerate from `source.json` instead.

## Warnings
- A seeded 0-turn run is not a pass (attempt_01, verifier 5/7).
- The executor's own checks are not the pass signal. attempt_02 did not run the verifier itself; its pass came from the verifier verdict.
