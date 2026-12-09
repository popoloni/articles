# Dream log

## Sources reviewed
- input_store/ (4 files): pitfalls, codebase, workflow, dream_log.
- sessions/001-M1-attempt_01.md: header says "Verifier after this attempt: 4/4 passed", 0 executor turns, stop=seeded, no transcript. This conflicts with the store's 3/4 FAIL M1.boundary record.
- No session file for attempt_02 is present in sessions/, although the input store cites its 4/4 verdict and 10-turn transcript.

## Corrections to the prior store
- The prior store said 001 showed 4/4 and that 002 was missing. The session file supports 4/4 for 001, and 002 is not in `sessions/`. The prior store's 3/4 claim for 001 is not supported by the session data available here.
- The "unverified" labels were removed from the `<=` rule, handoff regeneration, and boundary checks in the input store. Those labels are restored: the evidence cited for them is not in `sessions/`.

## Curation decisions (operator: curate only verified corrections)
- The `<=` rule is kept as the spec-stated rule (SPEC AC-1.1, as recorded in the store). It is not promoted as a verified verdict correction, because the verdict history conflicts.
- Handoff regeneration and boundary checks are kept but marked unverified.
- Not promoted: any lesson for authorized/reviewed false cases, since they were not tested.
- Only one task (M1) is observed, so these are single-task lessons, not general patterns.
- Open item: confirm whether attempt_01 failed (3/4) or passed (4/4), and provide the attempt_02 session file.
