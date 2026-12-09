# Milestone M1 (release-decision recommendation)

## Status (verified by transcript)
- M1 passed in sessions/002-M1-attempt_02.md: 12 turns, stop=success, verifier 4/4 passed. The transcript shows the fix and the checks.
- sessions/001-M1-attempt_01.md: 0 turns, stop=seeded, empty transcript. Its verifier header reads 3/4 passed with FAIL M1.boundary. The earlier store's "4/4" for this file conflicts with the session file and is discarded. It gives no evidence about the code.

## Spec facts (quoted from SPEC.md in attempt_02; SPEC.md is not in the store)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Observed records
- R12 (input store): amount 304, limit 304, all flags true, version 2, source_ref EVID-12-v2.
- R14 (attempt_02): amount 336, limit 338, all flags true, version 3, source_ref EVID-14-v3. Regenerated decision: true.
