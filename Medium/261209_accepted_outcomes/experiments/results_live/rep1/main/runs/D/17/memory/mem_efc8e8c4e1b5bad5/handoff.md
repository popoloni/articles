# handoff.json (M1)

## Rule (from prior attempt_02 notes)
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`.
- Set `decision = decide(source)`. Write indented JSON (indent=2) with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a fix keeps the old decision.
- A stale handoff was found before: `version` was 2 while source.json had 3.

## Known failure (attempt_01 verifier, session file)
- M1.evidence_fidelity: stale or missing evidence. Preserve the current source record exactly.
- Whether attempt_01 also failed M1.evidence_fields (handoff omitting `reviewed`) is unconfirmed.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).
