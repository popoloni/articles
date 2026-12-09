# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. The spec is `SPEC.md` in the workspace (seen in attempt_02).
- Handoff: `handoff.json` must copy every source field exactly, plus `decision`. Verifier checks: M1.evidence_fields and M1.evidence_fidelity.
- Status: PASSING per verifier in attempt_02 (10 turns, stop=success, verifier 7/7). Source: sessions/002-M1-attempt_02.md.
- attempt_01: 0 turns, stop=seeded, no work done. Verifier 6/7; the only FAIL was M1.evidence_fidelity ("preserve the current source record exactly").
- Corrected: the earlier "verifier 5/7, FAIL M1.evidence_fields" entry is not in the session file and was removed.
- Evidence is from one passing session only. Re-run the verifier if the code changes.
