# Milestone M1 (release-decision recommendation)

## Status (verified against sessions)
- sessions/001-M1-attempt_01: 3/4 verifier result. FAIL M1.boundary: amount == limit must be allowed. Executor recorded 0 turns (stop=seeded). The earlier "4/4 passed" header for this attempt is contradicted by the session file and is dropped.
- sessions/002-M1-attempt_02: 4/4 verifier pass. Executor 9 turns, stop=success. It fixed the boundary bug (see pitfalls.md).
- Verified correction: `decide()` must use `<=` on amount vs limit, not `<`. The handoff `decision` must be regenerated from `decide()`.

## Spec facts (from SPEC.md, quoted in session 002 and the earlier store)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Observed records
- R18 (session 002): amount 406, limit 406, all flags true, version 3, source_ref EVID-18-v3. Correct decision: true.
- R12 and R14 (earlier store, not checked against any session): kept as unverified reference only.
