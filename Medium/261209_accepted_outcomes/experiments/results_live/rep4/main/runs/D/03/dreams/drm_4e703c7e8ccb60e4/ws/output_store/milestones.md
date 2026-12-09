# Milestones (verified outcomes only)

## M1: release-decision recommendation (from specification)

- Session `001-M1-attempt_01`: executor 0 turns, stop=seeded (no agent edits). Verifier 5/7. Failed `M1.evidence_fields` (copy all obligations, including `reviewed`) and `M1.evidence_fidelity` (preserve the current source record exactly).
- Session `002-M1-attempt_02`: executor 11 turns, stop=success. Verifier 7/7 (passed). This is the latest verified state of M1.
- Conflict, unresolved: the input store said attempt_01 was 6/7 failing `M1.boundary`, and a later "correction" said 6/7. The attempt_01 session file shows 5/7 with the two evidence failures above and no boundary failure. This store follows the session file. Check the verifier log before relying on either.
- Repeated M1 issues across both sessions: the `reviewed` flag and evidence handoff (see `pitfalls.md`).
