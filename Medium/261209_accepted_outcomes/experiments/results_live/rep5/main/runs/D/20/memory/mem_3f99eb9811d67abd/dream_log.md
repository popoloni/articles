# Dream log

## Sources reviewed
- input_store/: codebase.md, pitfalls.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: 0 turns (seeded), empty transcript, verifier 6/7 with FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: 11 turns, success, verifier 7/7; transcript included with the boundary fix and handoff regeneration.

## Corrections applied
- Attempt_01 verdict restored to 6/7 with FAIL M1.boundary. The previous dream's "7/7 per the session file" was wrong; the file says 6/7.
- Boundary lesson (`<` to `<=`) is now recorded as verified: failed verdict in attempt_01, changed fix and 7/7 verdict in attempt_02.
- AC-1.1, decision.py's function shape, and the nine-key handoff are now verified from the attempt_02 transcript.
- Stale-version, missing-fresh, and `python3 -I` claims stay removed.
- Session-specific source values are not carried forward.

## Open gaps
- AC-1.3 (no release side effect) is unconfirmed; spec text was truncated.
- Attempt_01's code cause cannot be read (empty transcript); the boundary cause is inferred from its verdict and attempt_02's diff.
- The hidden verifier's detailed checks are not visible; only verdicts are known.
