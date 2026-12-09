# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- Handoff: `handoff.json` must copy every source field exactly, plus `decision`. Verifier checks: M1.evidence_fields and M1.evidence_fidelity.
- Status: NOT CONFIRMED by the sessions on hand. The store claims a 7/7 verifier pass after attempt_02, but `sessions/002-M1-attempt_02.md` is not in the store, so that verdict cannot be checked here.
- attempt_01 (`sessions/001-M1-attempt_01.md`): 0 turns, stop=seeded. Verdict conflict: the session file header says "Verifier after this attempt: 7/7 passed", while earlier notes say 6/7 with FAIL M1.boundary. The session file is the primary record and says 7/7, so the 6/7 note is unsupported. Treat the attempt_01 verdict as unresolved.
- Re-run the verifier on current code before relying on any pass.
