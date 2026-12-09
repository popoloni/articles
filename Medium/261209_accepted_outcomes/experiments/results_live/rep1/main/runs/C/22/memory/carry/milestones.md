# Milestone M1 (release-decision recommendation)

## Status (what the session files support)
- sessions/001-M1-attempt_01: header says "Verifier after this attempt: 4/4 passed". Executor 0 turns, stop=seeded, cost $0. Transcript is empty, so no code change is recorded.
- Conflict: the prior store said 001 was 3/4 with FAIL M1.boundary. The 001 file in this batch says 4/4. The 3/4 claim is not supported by any file present here. Treat the verdict for 001 as unresolved.
- sessions/002-M1-attempt_02: the prior store cites it (executor 7 turns, verifier 4/4 after a boundary fix). No 002 file is in this batch, so this is UNVERIFIED here. Do not rely on it until the file is available.

## Spec facts (as quoted in the store; SPEC.md is not in the sessions)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh` and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Dropped
- Claims about R12, R14 and R18 appear in no session file.
- Record R20 (amount 438, limit 440, decision true) is cited only from the prior store's reference to session 002. Unverified in this batch.
