# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded, no transcript). Verifier 6/7; FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: executor 10 turns, stop=success. Verifier 7/7 after fix.

## Corrections applied
- The prior store said session 001 was 7/7 with no defect. The session 001 file says 6/7 with FAIL M1.boundary. The prior store was wrong and is replaced.
- The prior store's "held" session 002 claims (decide() missing `fresh`; handoff.json stale `version` 0 vs 1; R04 167/168) are contradicted by the session 002 file: decide() already checks `fresh`, handoff.json already had version 1, and the record was R06 (202/202). Dropped.
- Session 002's fix (`<` to `<=`) is now curated as a verified correction in pitfalls.md.

## Open gaps
- Session 001 has no transcript, so its failure cause is inferred only from the check name and not confirmed.
- Two sessions only. The cross-session pattern is one boundary defect and its fix; it is not yet a confirmed recurring trend.
