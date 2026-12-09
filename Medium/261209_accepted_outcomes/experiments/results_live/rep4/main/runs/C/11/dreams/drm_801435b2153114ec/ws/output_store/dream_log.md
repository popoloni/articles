# Dream log

## Sources reviewed
- input_store/ (4 files): pitfalls, codebase, workflow, dream_log.
- sessions/001-M1-attempt_01.md: header says "Verifier after this attempt: 4/4 passed", 0 executor turns, stop=seeded, no transcript. This conflicts with the store's 3/4 FAIL M1.boundary record.
- No session file for attempt_02 is in sessions/, although the input store cites its 4/4 verdict and 10-turn transcript.

## Corrections
- The prior store said 001 showed 3/4 and 002 passed 4/4. The session file supports 4/4 for 001 only, and it is a seeded run with no executor work. The 3/4 claim for 001 is not supported by the session data here.
- The "unverified" labels on the `<=` rule, handoff regeneration, and boundary checks are kept. The evidence cited for them is not in `sessions/`.

## Curation decisions (operator: curate only verified corrections)
- The `<=` rule stays as the spec-stated rule (SPEC AC-1.1, as recorded in the store). It is not promoted as a verified verdict correction, because the verdict history conflicts.
- Handoff regeneration and boundary checks are kept but marked unverified.
- Not promoted: any lesson about authorized/reviewed false cases, since they were not tested.
- Only one task (M1) is observed, so these are single-task notes, not general patterns.

## Latest pass
- Re-read all 4 store files and sessions/001-M1-attempt_01.md. No new verified corrections were found, so the store content is unchanged apart from this note.
- The only session evidence is a seeded attempt_01 run with 0 executor turns. It is not enough to confirm or refute any lesson, so all unverified items remain labelled.

## Open items
- Confirm whether attempt_01 failed (3/4) or passed (4/4).
- Provide the attempt_02 session file.
