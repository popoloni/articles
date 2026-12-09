# Pitfalls (only where a verifier verdict is on record)

## Decision function
- The prior note says `decide()` omitted `fresh` at the start of attempt_02, and that adding it fixed the verifier result. The attempt_02 transcript is not in the store, so this is unverified.
- Keep the `<=` comparison. No session evidence shows the limit comparison is the bug.

## Handoff
- The prior note says `handoff.json` was stale (`version` 2 vs `source.json` `version` 3) at attempt_02. Also unverified, for the same reason.
- Do not hand-edit handoff values. Regenerate from `source.json` so every field matches the source exactly.

## Warnings
- A 0-turn seeded run is not a pass. The only session on record (attempt_01) shows 0 turns and no work.
- The executor's own checks are not the pass signal. Use the verifier verdict.
