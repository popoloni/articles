# Milestone M1 (release-decision recommendation)

## Status (what the sessions actually show)
- Only one session file is in the dream input: sessions/001-M1-attempt_01.md. It has 0 turns, stop=seeded, and an empty transcript. Its own header says "Verifier after this attempt: 4/4 passed."
- The store previously said this file showed 3/4 with FAIL M1.boundary. The session file does not say that, so that claim is discarded.
- The store also says M1 passed in sessions/002-M1-attempt_02.md (12 turns, 4/4). That file is not in sessions/, so the pass is unverified here.
- Net: no verified code change is evidenced in the provided sessions.

## Spec facts (quoted in the store from SPEC.md; SPEC.md is not in this store)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Observed records (from the store, unverified against sessions)
- R12: amount 304, limit 304, all flags true, version 2, source_ref EVID-12-v2.
- R14: amount 336, limit 338, all flags true, version 3, source_ref EVID-14-v3. Reported regenerated decision: true.
