# Milestone M1 (release-decision recommendation)

## Status (verified against session files)
- sessions/001-M1-attempt_01: verifier 3/4 passed. FAIL M1.boundary: "amount == limit must be allowed when all other conditions hold". Executor 0 turns, stop=seeded, so the seeded `decide()` was left unchanged.
- sessions/002-M1-attempt_02: executor 7 turns, stop=success. Verifier 4/4 passed after the boundary fix. This is the current verified state.
- Earlier store notes that 001 passed 4/4 and that 002 was missing were wrong. Both files are present, and 001's header says 3/4.
- Claims about R12, R14 and R18 appear in no session file. They are dropped.

## Spec facts (as quoted in the store; SPEC.md text is not in the sessions)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh` and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Latest verified record (session 002)
- R20: amount 438, limit 440, all flags true, version 4, source_ref EVID-20-v4. Decision: true.
