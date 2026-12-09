# handoff.json (M1)

## Rule — VERIFIED
- Generate handoff.json from source.json by script; do not hand-edit it. attempt_02 did this and its verifier passed 7/7.
- Procedure: load source.json, copy every source field unchanged (including `reviewed`), set `decision = decide(source)`, write indented JSON with a trailing newline.
- Attempt_01 failed the verifier on evidence fields: its handoff was missing `reviewed` (FAIL M1.evidence_fields; FAIL M1.evidence_fidelity, "preserve the current source record exactly").
- Regenerate after any change to decide(). A stale handoff keeps the old decision.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Observed
- Example record R09 (attempt_02): amount 253, limit 253, authorized/fresh/reviewed true, version 2, source_ref EVID-09-v2. Expected decision: true.
- Earlier store used R08 (amount 234, limit 236). No session in this batch shows R08 output, so it is kept only as an unverified example.
- Dropped as unsupported: the "202 == 202 decision false" note and the "version drift" note.
