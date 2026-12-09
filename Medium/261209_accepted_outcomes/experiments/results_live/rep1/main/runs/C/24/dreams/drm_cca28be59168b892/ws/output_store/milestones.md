# Milestone M1 (release-decision recommendation)

## Status (from session files)
- Attempt 01: verifier header "3/4 passed", with FAIL M1.boundary ("amount == limit must be allowed"). Executor ran 0 turns, stop=seeded, cost $0, transcript empty. This supersedes the earlier "4/4" note, which the session file does not support.
- Attempt 02: verifier "4/4 passed" after the fix below. Executor 11 turns, stop=success. This is the latest verified outcome for M1.

## Spec facts (quoted from SPEC.md as read in attempt 02)
- AC-1.1: `decide(record)` returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` is computed by `decide()`, not hand-edited.
- AC-1.3: `decide()` has no side effects.

## Record R24 (from source.json, attempt 02)
- amount 508, limit 508, authorized/fresh/reviewed true, version 4, source_ref EVID-24-v4. Expected decision: true.
