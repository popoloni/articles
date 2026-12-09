# Milestone status: M1 (release-decision recommendation)

- M1 attempt_01: verifier passed 6/7. Failing check: M1.boundary (amount == limit must be allowed). Executor made no recorded changes (0 turns, stop=seeded).
- M1 attempt_02: executor ran 10 turns, stop=success. Verifier passed 7/7 after this attempt. This supersedes attempt_01's status.
- The earlier note that attempt_01 passed 7/7 was wrong; the session record shows 6/7.
- Spec reference (read-only): AC-1.1 of the M1 spec defines `decide(record)` as true only when amount <= limit, authorized, fresh, and reviewed all hold. Equality is allowed.
- Verified correction: see pitfalls.md (inclusive boundary).
