# Milestone M1 (release-decision recommendation)

## Current status (verified by transcript)
- attempt_01 (sessions/001-M1-attempt_01.md): 0 turns, stop=seeded, empty transcript. The verifier output in that file reports 3/4 passed with FAIL M1.boundary. The older store's "4/4 passed" header for this attempt is contradicted by the file and is discarded.
- attempt_02 (sessions/002-M1-attempt_02.md): 11 turns, stop=success, verifier 4/4 passed. The transcript is present in sessions/ (the older store said it was absent; that was wrong). It fixed the boundary failure.
- Current verified status of M1: passing 4/4 after attempt_02.

## Spec facts (quoted from SPEC.md as read in attempt_02)
- AC-1.1: `decide(record)` returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.3: `decide()` has no release side effect.
- Source record for R12: amount 304, limit 304, all flags true, version 2, source_ref EVID-12-v2.
