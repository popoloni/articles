# handoff.json (M1)

## Rule
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`.
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a change keeps the old decision.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Unverified
- Earlier notes say handoff.json for R18 (amount == limit == 406) once had `decision: false`. Not confirmed by any session in this store; check the decision field directly rather than assuming it.
