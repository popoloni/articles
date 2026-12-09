# handoff.json (M1)

## Rule
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`. Omitting `reviewed` failed the verifier (M1.evidence_fields, sessions/001).
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a change keeps the old decision.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Verified example
- sessions/002: R21 (amount 457, limit 457, all flags true, version 4, source_ref EVID-21-v4). Handoff includes `reviewed: true` and `decision: true`. Verifier: 7/7 passed. (An earlier entry citing R20 is not supported by the sessions and was removed.)
