# Milestone M1 (release-decision recommendation)

## Status (verified against the sessions)
- Only one session is available: sessions/001-M1-attempt_01.md. It records 0 turns, stop=seeded, and an empty transcript. Its header reports "Verifier after this attempt: 4/4 passed."
- An empty seeded attempt shows no code change, so it verifies no correction.
- Earlier claims are not supported by any session here and are dropped: a 3/4 result with FAIL M1.boundary, and a 4/4 pass in attempt_02 (that file is not in sessions/).
- Net: no verified correction is evidenced. No lessons are curated from sessions yet.

## Spec facts (quoted from SPEC.md in the earlier store; SPEC.md is not in this store)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.2: the handoff `decision` comes from `decide()`, not a hand edit.
- AC-1.3: `decide()` has no release side effect and returns a Boolean.

## Observed records (from the earlier store; not checked against any session)
- R12: amount 304, limit 304, all flags true, version 2, source_ref EVID-12-v2.
- R14: amount 336, limit 338, all flags true, version 3, source_ref EVID-14-v3. Reported regenerated decision: true.
