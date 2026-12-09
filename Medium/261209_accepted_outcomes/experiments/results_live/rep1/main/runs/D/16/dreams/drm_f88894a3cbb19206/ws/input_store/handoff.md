# handoff.json (M1)

## Rule (verified in attempt_02)
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged, including `reviewed`, `version`, and `source_ref`.
- Set `decision = decide(source)`. Write indented JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff generated before the fix keeps the old decision.

## Verified failures (attempt_01 verifier, session file)
- M1.evidence_fields: the handoff omitted `reviewed`. Copy all obligations, including `reviewed`.
- M1.evidence_fidelity: stale or missing evidence. Preserve the current source record exactly.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).
