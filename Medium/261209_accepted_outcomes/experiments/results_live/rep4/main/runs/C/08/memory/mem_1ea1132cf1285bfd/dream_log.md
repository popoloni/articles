# Dream log

## Sources reviewed
- input_store/ (4 files): pitfalls, codebase, workflow, dream_log.
- sessions/001-M1-attempt_01.md: verifier 3/4, FAIL M1.boundary. 0 executor turns, stop=seeded, no transcript.
- sessions/002-M1-attempt_02.md: verifier 4/4 after `<` was changed to `<=`. 10 turns, stop=success, transcript present.

## Corrections to the prior store
- The prior store said 001 showed 4/4 and that 002 was missing. Both were wrong: 001 shows 3/4, and 002 is present.
- The "unverified" labels on the `<=` rule, handoff regeneration, and the boundary checks are removed. They are backed by the 002 transcript and verdict.

## Curation decisions (operator: curate only verified corrections)
- Promoted: inclusive limit (`<=`) as a verified correction (3/4 to 4/4).
- Promoted: regenerate handoff.json via decide() and check source fields.
- Not promoted: any lesson for authorized/reviewed false cases, since they were not tested.
- Only one fix pattern is observed across these two sessions, so this is a single-task lesson, not a general pattern.
