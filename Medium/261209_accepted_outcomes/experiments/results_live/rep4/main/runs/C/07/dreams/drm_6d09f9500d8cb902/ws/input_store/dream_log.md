# Dream log

## Sources reviewed (this run)
- input_store/ (4 files): pitfalls, codebase, workflow, dream_log.
- sessions/001-M1-attempt_01.md: verifier 3/4, FAIL M1.boundary. Executor had 0 turns and no transcript.
- sessions/002-M1-attempt_02.md: 11 turns, verifier 4/4 passed after changing `<` to `<=` in decision.py and regenerating handoff.json.

## Curation decisions (operator: curate only verified corrections)
- Promoted the inclusive-limit lesson from unverified to verified: the failing verdict (attempt_01) and the passing verdict after the fix (attempt_02) both appear in this run.
- Corrected the stale claim that attempt_01 passed 4/4. The session file shows 3/4.
- Promoted the handoff.json regeneration practice: verified by attempt_02 and the 4/4 verdict.
- Added the boundary check list to workflow.md based on the inline checks run in attempt_02.
- Dropped: the observed record R02 (prior log only, not in sessions), and the `python3 -I` import note (single-session, not verified in this run).
- Patterns: the boundary-comparison error recurred in attempt_01 and was fixed in attempt_02. Recorded in pitfalls.md.
