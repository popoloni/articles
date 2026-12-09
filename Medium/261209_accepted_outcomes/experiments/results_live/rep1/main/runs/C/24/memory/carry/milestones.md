# Milestone M1 (release-decision recommendation)

## Status (only what the session files support)
- sessions/001-M1-attempt_01: header says "Verifier after this attempt: 4/4 passed". Executor ran 0 turns, stop=seeded, cost $0. The transcript is empty, so no code change is recorded. Treat the 4/4 header as the only verdict on record; it is not corroborated by any transcript.
- Earlier claim of 3/4 with FAIL M1.boundary: not supported by any file in this batch. Unresolved.
- sessions/002-M1-attempt_02: cited by an earlier store but absent from this batch. Unverified; do not rely on it.

## Spec facts (quoted in an earlier store; SPEC.md is not in the sessions)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh` and `reviewed` are all true.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.
- Treat these as unconfirmed quotes. Check them against the specification itself.

## Dropped (no session support)
- Claims about R12, R14, R18, and R20 (amount 438, limit 440).
