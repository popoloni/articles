# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1 (SPEC.md): `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- AC-1.3: `decide()` returns a Boolean with no side effects.
- Handoff: `handoff.json` copies every source field from `source.json` exactly, plus `decision`. Checked by M1.evidence_fields and M1.evidence_fidelity.
- attempt_01 (sessions/001): 0 turns, stop=seeded, no code work. Verifier verdict on record: 6/7, FAIL M1.evidence_fidelity only.
- attempt_02 (sessions/002): 9 turns, stop=success. Verifier verdict on record: 7/7 passed. The executor said it could not run the verifier itself, so the recorded verdict is the pass signal.
- Re-run the verifier on current code before relying on a pass after any further change.
