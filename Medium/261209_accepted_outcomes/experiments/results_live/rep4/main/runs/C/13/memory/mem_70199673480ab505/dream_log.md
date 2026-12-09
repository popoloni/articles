# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/ holds only 001-M1-attempt_01.md. The attempt_02 session file cited by the prior store is absent.

## Conflicts found
- Prior store: attempt_01 verifier 3/4, FAIL M1.boundary. Session file 001: "Verifier after this attempt: 4/4 passed", 0 executor turns, stop=seeded. The session file is the primary source here, but it has no transcript, so neither version is confirmed. Both are recorded above; neither is promoted as a verified correction.
- Prior store said the attempt_02 transcript had 12 executor turns. That transcript is not in this run, so the claim is dropped.

## Curation decisions (operator: curate only verified corrections)
- Kept: the `<=` limit rule, as spec-backed guidance (SPEC AC-1.1 as recorded), flagged as not confirmed by a session in this run.
- Demoted to unverified: handoff regeneration, the in-memory boundary checks, the R08/R12 record values, and the `__pycache__` note. None is supported by a session in this run.
- Not promoted: any claim that the hidden verifier was run by the agent.

## Open items
- Confirm which verifier verdict is correct for attempt_01 (3/4 or 4/4).
- Add the attempt_02 session file if it exists, so the `<` to `<=` fix can be checked.
