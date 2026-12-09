# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1 (SPEC): `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- Handoff: `handoff.json` must copy every source field exactly, plus `decision`. Verifier checks: M1.evidence_fields and M1.evidence_fidelity.
- Status: PASSING per verifier after attempt_02 (`sessions/002-M1-attempt_02.md`, header: "Verifier after this attempt: 7/7 passed"). The executor in that run said it could not run the verifier itself; the recorded verdict is the pass signal.
- attempt_01 (`sessions/001-M1-attempt_01.md`): 0 turns, stop=seeded, no code work. Verifier verdict on record: 5/7 passed, FAIL M1.evidence_fields and FAIL M1.evidence_fidelity.
- The earlier entry citing a 6/7 verdict with FAIL M1.boundary for attempt_01 does not match the session record and is withdrawn.
- Re-run the verifier on current code before relying on a pass after any further change.
