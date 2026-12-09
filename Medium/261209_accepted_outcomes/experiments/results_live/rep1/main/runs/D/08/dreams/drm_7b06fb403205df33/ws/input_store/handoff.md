# handoff.json (M1)

## Rule
- Generate handoff.json from source.json; do not hand-edit it.
- Procedure: load source.json, copy every field unchanged, set `decision = decide(source)`, write indented JSON with a trailing newline.
- Command pattern used before: `python3 -B -c "..."` with `sys.path.insert(0,'.')`. `-B` avoids writing `__pycache__`.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Check decide() on the boundary and failing cases (see pitfalls.md).

## Observed (single report, not re-verified in this batch)
- An earlier attempt's handoff.json had `"decision": false` at amount == limit (202 == 202), which a later note attributes to the `<` boundary bug. Regenerate after any decide() change.
- Dropped as unsupported: "version drift" (`version: 0` vs source `1`).
