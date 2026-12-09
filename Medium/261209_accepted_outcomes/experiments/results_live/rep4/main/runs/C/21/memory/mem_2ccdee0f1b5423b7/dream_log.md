# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: 001-M1-attempt_01.md only.

## Conflicts found (not resolved by the sessions)
- Earlier store said 002 (attempt_02) was present and verified 4/4. No 002 file exists in sessions/.
- Earlier store said attempt_01 verified 3/4 FAIL M1.boundary. Session 001's header says 4/4 passed, with 0 executor turns and an empty transcript.
- The earlier "inclusive limit check" lesson therefore rests on sources that are not present. It is kept as unverified.

## Curation (operator rule: keep only lessons from verified corrections)
- No correction is verified by the available sessions. Inclusive limit check kept as UNVERIFIED with a test instruction.
- Handoff regeneration via `decide()` kept as UNVERIFIED.
- Removed: per-run record values (R08/R12/R14/R20); `__pycache__` cleanup; `python3 -I` workaround (not in any session).

## Open items
- Restore or confirm the 002 session and the full 001 transcript; then re-run curation.
- SPEC.md and the AC references are not in the sessions; confirm them from the workspace SPEC.md before relying on them.
