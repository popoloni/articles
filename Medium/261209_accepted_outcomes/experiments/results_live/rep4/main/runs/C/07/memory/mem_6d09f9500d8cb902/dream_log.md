# Dream log

## Sources reviewed (this run)
- input_store/ (4 files): pitfalls, codebase, workflow, dream_log.
- sessions/001-M1-attempt_01.md: header says verifier 4/4 passed, 0 turns, stop=seeded, no transcript.
- No session file for attempt_02 is present, although the prior log cites one.

## Conflicts found
- Prior pitfall says attempt_01 was 3/4 (FAIL M1.boundary). This run's session file says 4/4. Unresolved.
- Prior log cites a 11-turn attempt_02 (4/4 after `<` to `<=`). It is not in sessions/, so it cannot be verified in this run.

## Curation decisions (operator: curate only verified corrections)
- No new lesson promoted: this run has only one session, and it has no transcript, so no correction is verified here.
- Inclusive-limit rule kept as a check to apply, not as a confirmed verifier result (see pitfalls.md).
- handoff.json regeneration and the boundary check list kept but marked unverified in this run (see codebase.md, workflow.md).
- Dropped nothing, except the prior "verified" labels, which the current evidence does not support.
