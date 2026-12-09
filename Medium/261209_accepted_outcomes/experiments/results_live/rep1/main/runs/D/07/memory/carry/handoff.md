# handoff.json (M1)

## Rule
- Generate handoff.json from source.json; do not hand-edit it.
- Procedure (used in attempt_02): load source.json, copy every field unchanged, set `decision = decide(source)`, write indented JSON with a trailing newline.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Check decide() on the boundary and failing cases (see pitfalls.md).

## Observed
- Before the fix, attempt_02's handoff.json had `"decision": false` at amount == limit (202 == 202). This was the boundary bug. After the fix and regeneration it is `true`.
- Version drift (`version: 0` vs source `1`) is NOT supported by the transcript, which shows both at 1. Dropped.
- Command used: `python3 -B -c "..."` with `sys.path.insert(0,'.')`. `-B` avoids writing `__pycache__`.
