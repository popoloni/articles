# Milestone status: M1 (release-decision recommendation)

- Attempt_01 (session 001): executor ran 0 turns and changed nothing (stop=seeded, cost $0). Verifier verdict 6/7, failing M1.boundary ("amount == limit must be allowed when all other conditions hold"). Earlier notes claiming 7/7 for this attempt are contradicted by the session file.
- Attempt_02 (session 002): executor ran 9 turns (stop=success). Verifier verdict 7/7 passed. This is the verified passing state for M1.
- Spec AC-1.1 (as quoted in session 002): `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Correction that achieved 7/7: `decision.py` used strict `<`; changed to `<=`. Handoff `decision` was false as a consequence and became true after regeneration.
- See pitfalls.md and workflow.md.
