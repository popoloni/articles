# handoff.json (M1)

## Rule (verified in attempt_02 transcript)
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`.
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a fix keeps the old decision.

## Verified failure
- attempt_01 left handoff.json with `decision: false` for source R18 (amount == limit == 406). The strict `<` in decide() caused this. Session 001 verifier: FAIL M1.boundary.
- attempt_02 regenerated handoff.json after the fix: `decision: true`, all source fields copied unchanged, verifier 7/7.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).
