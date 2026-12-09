# handoff.json (M1)

## Rule (from store; attempt_02 verification not in sessions/)
- Generate handoff.json from source.json by script; do not hand-edit it.
- Procedure: load source.json, copy every source field unchanged (including `reviewed` and `version`), set `decision = decide(source)`, write indented JSON with a trailing newline.
- Regenerate after any change to decide(). A stale handoff keeps the old decision.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Removed
- The R10 worked example and the "attempt_02 passed 7/7" claim cite a transcript that is not in sessions/. Removed until it can be checked.
