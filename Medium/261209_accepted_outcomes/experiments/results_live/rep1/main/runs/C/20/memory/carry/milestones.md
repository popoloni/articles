# Milestone M1 (release-decision recommendation)

## Status (checked this dream)
- sessions/001-M1-attempt_01: header says "Verifier after this attempt: 4/4 passed"; executor 0 turns, stop=seeded, cost $0.000; transcript is empty. Nothing in this session shows a boundary failure.
- The earlier store said attempt_01 scored 3/4 (FAIL M1.boundary). That verdict is NOT in any session file available here, and it conflicts with the session header. Treat it as unverified; do not rely on it.
- sessions/002-M1-attempt_02 is cited by the store (4/4 pass, 9 turns) but is not present in sessions/ for this job. Its claims are carried forward as unverified until re-checked.

## Spec facts (as quoted in the store; SPEC.md not available in this job)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Observed records
- R18 (cited from session 002, not re-checked here): amount 406, limit 406, all flags true, version 3, source_ref EVID-18-v3. Store's expected decision: true.
- R12 and R14: unverified reference only.
