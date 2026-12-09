# handoff.json (M1)

## Rule — VERIFIED
- Generate handoff.json from source.json by script; do not hand-edit it. attempt_02 did this and its verifier passed 7/7.
- Procedure: load source.json, copy every source field unchanged (including `reviewed` and `version`), set `decision = decide(source)`, write indented JSON with a trailing newline.
- Attempt_01's handoff was missing `reviewed` and failed evidence checks.
- Regenerate after any change to decide(). A stale handoff keeps the old decision.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Observed example (attempt_02 transcript)
- Record R10: amount 269, limit 270, authorized/fresh/reviewed true, version 2, source_ref EVID-10-v2. Expected decision: true.
- Attempt_02's own script reported "checks passed; decision = True" for this record. It did not run the independent verifier itself.
- Removed as unsupported: the R09 and R08 examples, the "202 == 202 decision false" note, and the "version drift" note from earlier store versions.
