# handoff.json (M1)

## Rule — VERIFIED
- Generate handoff.json from source.json by script; do not hand-edit it. attempt_02 did this and its verifier passed.
- Procedure: load source.json, copy every field unchanged, set `decision = decide(source)`, write indented JSON with a trailing newline.
- Pattern used: `python3 -B -c "..."` with `sys.path.insert(0,'.')`. `-B` avoids writing `__pycache__`.
- Regenerate after any change to decide(). A stale handoff keeps the old decision.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Run decide() on the boundary and failing cases (see pitfalls.md).

## Observed
- R08 source: amount 234, limit 236, authorized/fresh/reviewed true, version 2, source_ref EVID-08-v2. Expected decision: true.
- Dropped as unsupported: the "202 == 202 decision false" note and the "version drift" note. No session in this batch supports them.
