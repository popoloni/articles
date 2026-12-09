# handoff.json (M1)

## Rule
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`. Omitting a source field (`reviewed` in attempt_01) failed the verifier.
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a change keeps the old decision.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Verified example
- sessions/002: R22 (amount 473, limit 474, all flags true, version 4, source_ref EVID-22-v4). Handoff has `decision: true`. Verifier: 7/7 passed.
- Correction: the earlier R21 example is not supported by the transcripts and was replaced.
