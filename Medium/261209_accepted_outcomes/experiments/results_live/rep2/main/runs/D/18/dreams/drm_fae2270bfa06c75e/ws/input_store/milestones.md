# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- Handoff: `handoff.json` must copy every source field exactly, plus `decision`. Verifier checks: M1.evidence_fields and M1.evidence_fidelity.
- Status: UNCONFIRMED. The earlier "PASSING in attempt_02 (verifier 7/7)" claim cites `sessions/002-M1-attempt_02.md`, which is not in the session store. The only session present is attempt_01.
- attempt_01 (session file): 0 turns, stop=seeded, no work done. Session file records verifier 7/7. The prior note recorded 6/7 with FAIL M1.evidence_fidelity; this conflicts with the session file and is unresolved.
- Re-run the verifier on the current code before treating M1 as passing.
