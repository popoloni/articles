# Dream log

## Sources reviewed
- input_store/: codebase.md, pitfalls.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: 0 turns (seeded). Verifier 6/7, FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: 9 turns, verifier 7/7. Contains the transcript that the earlier notes said was missing.

## Corrections applied
- Attempt_01 verdict restored to 6/7 with FAIL M1.boundary. The input store's "7/7" entry was contradicted by the session file.
- Attempt_02 claims (stale `version`, missing `fresh`, `python3 -I` failure) are not supported by its transcript and stay removed. The earlier note's "10 turns" is replaced by the file's 9 turns.
- Boundary fix (`<` to `<=`) recorded as a verified correction: failed in attempt_01, passed in attempt_02.
- Session-specific source values (e.g. record R18) are not carried forward.

## Open gaps
- AC-1.3 (no release side effect) still unconfirmed; spec text was truncated.
- The hidden verifier's detailed checks are not visible; only verdicts are known.
- Only two attempts exist, so cross-session patterns are limited to the boundary case.
