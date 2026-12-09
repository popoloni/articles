# handoff.json (M1)

## Rule (verified in attempt_02 transcript)
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`.
- Set `decision = decide(source)`. Write indented JSON (indent=2) with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a fix keeps the old decision.
- attempt_02 found the old handoff stale: `version` was 2 while source.json had 3.

## Verified failure (attempt_01 verifier, session file)
- M1.evidence_fidelity: stale or missing evidence. Preserve the current source record exactly.
- M1.evidence_fields: listed in older notes as the handoff omitting `reviewed`. The attempt_01 session file does not show this verdict, so treat it as unconfirmed.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).
</content>
