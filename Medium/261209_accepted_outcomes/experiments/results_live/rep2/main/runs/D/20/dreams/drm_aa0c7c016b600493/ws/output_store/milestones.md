# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- Handoff: `handoff.json` must copy every source field exactly, plus `decision`. Verifier checks: M1.evidence_fields and M1.evidence_fidelity.
- Status: PASSING after attempt_02 (`sessions/002-M1-attempt_02.md`, header: "Verifier after this attempt: 7/7 passed").
- attempt_01 (`sessions/001-M1-attempt_01.md`): 0 turns, stop=seeded, verifier 6/7 with FAIL M1.boundary. No code work was done in this attempt.
- Earlier store entries claiming attempt_01 was 7/7 were a misreading and are retracted.
- Re-run the verifier on current code before relying on a pass after any further change.
