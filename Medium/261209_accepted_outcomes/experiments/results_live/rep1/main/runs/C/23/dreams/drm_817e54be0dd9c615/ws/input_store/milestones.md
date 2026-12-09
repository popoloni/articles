# Milestone M1 (release-decision recommendation)

## Status (only what session files in this batch support)
- sessions/001-M1-attempt_01: header says "Verifier after this attempt: 4/4 passed". Executor ran 0 turns, stop=seeded, cost $0. Transcript is empty, so no code change is recorded.
- The earlier store's claim of 3/4 with FAIL M1.boundary is not supported by any file in this batch. Verdict for 001 is unresolved.
- sessions/002-M1-attempt_02 is cited by the earlier store but has no file here. Unverified; do not rely on it.

## Spec facts (quoted in the earlier store; SPEC.md is not in the sessions)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh` and `reviewed` are all true.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Dropped (no session support)
- Claims about R12, R14, R18, and R20 (amount 438, limit 440).
