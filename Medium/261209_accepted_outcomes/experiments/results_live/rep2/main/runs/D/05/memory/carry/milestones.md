# Milestone status: M1 (release-decision recommendation)

- Current status: M1 attempt_02 passed the verifier 7/7 (executor: 10 turns, stop=success). It supersedes attempt_01.
- M1 attempt_01: executor made no changes (0 turns, stop=seeded). Verifier result on record in the session file: 6/7, failing only M1.evidence_fidelity ("preserve the current source record exactly").
  - Earlier notes that said 5/7 (failing evidence_fields too) or 6/7 failing M1.boundary do not match the session record. Do not cite them as fact.
  - Earlier note that attempt_01 passed 7/7 was wrong.
- Spec reference (read-only, AC-1.1): `decide(record)` returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` all hold. Equality is allowed.
- See pitfalls.md for the verified corrections.
