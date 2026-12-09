# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. (Wording as quoted in attempt_02; the spec file is not in the workspace.)
- Handoff (verifier checks M1.evidence_fields and M1.evidence_fidelity): `handoff.json` must copy every source field, including `reviewed`, exactly, plus `decision`.
- Status: PASSING per verifier in attempt_02 (10 turns, stop=success, verifier 7/7). Source: sessions/002-M1-attempt_02.md.
- attempt_01: 0 turns, stop=seeded, no work done. Verifier 5/7; FAIL M1.evidence_fields ("copy all obligations including reviewed") and M1.evidence_fidelity ("preserve the current source record exactly").
- The earlier note that attempt_01 failed on M1.boundary (6/7) is not supported by the session file and has been removed.
- Evidence is from one passing session only. Re-run the verifier if the code changes.
