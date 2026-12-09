# Dream log

## Sources reviewed
- input_store/ (4 files) and sessions/001-M1-attempt_01.md and sessions/002-M1-attempt_02.md. Both session files are present.

## Corrections (verified against session files)
- attempt_01: verifier 3/4 passed, FAIL M1.boundary. The prior dream_log claim of 4/4 for this file was wrong. Its header says 3/4, with 0 executor turns and stop=seeded.
- attempt_02: the transcript is present (12 executor turns, not 10). Verifier 4/4 passed. The `<` to `<=` fix, the handoff regeneration, and the in-memory boundary checks are confirmed.
- The prior "unverified" labels on the `<=` rule, handoff regeneration, and boundary checks are removed. The evidence is now in the sessions.
- The stale R08 source record in the codebase notes is replaced with R12 from attempt_02.

## Curation decisions (operator: curate only verified corrections)
- Promoted: `<=` boundary rule; regenerate handoff from `decide()`.
- Not promoted: any claim that the hidden verifier was run. The agent did not run it, and its only result is the verifier verdict.
- Single task (M1), two attempts. These are task-level notes, not general patterns.

## Open items
- None from the sessions. The verifier's detailed check list for attempt_02 is not in the session file, only the 4/4 total.
