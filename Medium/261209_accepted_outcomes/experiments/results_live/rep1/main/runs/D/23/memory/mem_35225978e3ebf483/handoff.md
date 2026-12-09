# handoff.json (M1)

## Rule
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`. Omitting a source field (`reviewed` in attempt_01, per the prior store) failed the verifier.
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a change keeps the old decision.
- Stale example (prior store): starting handoff.json said `version: 3` while source.json said `4`. Regenerate; do not patch.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Verified example (from prior store, sessions/002 not in this dream's input)
- R22: amount 473, limit 474, all flags true, version 4, source_ref EVID-22-v4. Handoff has `decision: true`. Verifier: 7/7 passed.
