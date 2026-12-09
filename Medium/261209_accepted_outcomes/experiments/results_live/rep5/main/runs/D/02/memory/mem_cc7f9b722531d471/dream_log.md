# Dream log (drm_ade60e1c096a0526)

## Sources reviewed
- input_store/: 1 file, dream_log.md. The earlier log said 0 files; that was wrong. Its "no lessons" conclusion is superseded.
- sessions/001-M1-attempt_01.md: executor seeded, 0 turns. Verifier 6/7, FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: executor 13 turns, success. Verifier 7/7 after the fix.

## Lessons curated
- Verified correction: the M1 boundary is inclusive (`amount <= limit`). See pitfalls.md.
- Contract facts from the SPEC quoted in session 002. See codebase.md.
- Pattern: the M1 boundary failure appears in attempt_01, and attempt_02 fixed it. Only one failure in two sessions, so this is not a broad cross-session trend.

## Observed but not curated (no verifier confirmation)
- In session 002, `python3 -I -c` failed to import the local `decision.py`, because `-I` removes the working directory from sys.path. The agent reran without `-I`. The verifier did not flag this, so it is not recorded as a lesson.
- The agent added a docstring to `decision.py` saying the result is a recommendation, not a release. The contract does not require it.

## Open gaps
- Attempt_01 has no transcript, so its cause is known only from the verifier message.
- No later milestones or sessions are present.
