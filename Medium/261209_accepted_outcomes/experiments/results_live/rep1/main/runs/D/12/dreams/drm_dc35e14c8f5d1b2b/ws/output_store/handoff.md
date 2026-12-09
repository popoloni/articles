# handoff.json (M1)

## Rule (verified in attempt_02)
- Generate handoff.json from source.json by script; do not hand-edit it.
- Procedure: load source.json, copy every source field unchanged (including `reviewed` and `version`, and `source_ref`), set `decision = decide(source)`, write indented JSON with a trailing newline.
- Regenerate after any change to decide(). A stale handoff keeps the old decision.
- Observed stale case: handoff.json said `decision: false` for R12 (304 vs 304, all flags true) until regenerated after the `<=` fix, which then gave `true`.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).
