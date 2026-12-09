# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: only 001-M1-attempt_01.md is present.

## Curation (operator rule: keep only lessons from verified corrections)
- Session 001 has no transcript and no recorded correction: executor 0 turns, verifier 4/4 passed. No fail-then-fix correction is verified.
- Removed as unverified: the `python3 -I` import workaround, handoff regeneration steps, the `__pycache__` cleanup, and the claimed `<` failure / `<=` fix history.
- Removed: R08/R12/R14 record values, the 002-M1-attempt_02 claim (file absent), and the claim that the agent ran the hidden verifier.
- Kept: the inclusive limit rule (`<=`), sourced to SPEC AC-1.1 rather than to a session.

## Open items
- Verifying the fail-then-fix history needs the attempt_02 transcript and its verifier verdict.
- Procedural notes can be reinstated once a session shows them as a verified correction.
