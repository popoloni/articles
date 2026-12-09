# Milestone status: M1 (release-decision recommendation)

- M1 attempt_02 is the current status: executor ran 10 turns (stop=success); verifier passed 7/7 after this attempt. It supersedes attempt_01.
- M1 attempt_01: executor made no changes (0 turns, stop=seeded). The verdict is recorded inconsistently:
  - milestones.md and pitfalls.md say 6/7, failing M1.boundary.
  - The attempt_01 session record says 5/7, failing M1.evidence_fields and M1.evidence_fidelity.
  - Unresolved: the session record is the primary source, so treat the 5/7 verdict as the one on record. Do not cite 6/7 as fact.
- Earlier note that attempt_01 passed 7/7 was wrong.
- Spec reference (read-only): AC-1.1 defines `decide(record)` as true only when amount <= limit, authorized, fresh, and reviewed all hold. Equality is allowed.
- See pitfalls.md for the verified corrections.
