# handoff.json (M1)

## Rule
- Generate handoff.json from source.json by script. Do not hand-edit it (sessions/002 regenerated it with a script).
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`.
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a change keeps the old decision. In sessions/002 the handoff showed `decision: false` until decide() was fixed and regenerated, then `true`.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Observed case (sessions/002)
- Source R24: amount 508, limit 508, all flags true, version 4, source_ref EVID-24-v4. Correct decision: true.
</content>
