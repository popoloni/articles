# Dream log (drm_25ac7c8a81ac85a9)

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded). Verifier 5/7; FAIL M1.evidence_fields and M1.evidence_fidelity. No transcript.
- sessions/002-M1-attempt_02.md: executor 11 turns, success. Verifier 7/7 after the fix.

## Corrections to the input store
- Removed the claim that session 001 failed M1.boundary (verifier 6/7). The session file records 5/7 with two different FAILs.
- Removed the claim that session 002 changed `<` to `<=`. The transcript shows `<=` was already present; the fix added `reviewed`.
- Removed the R02/132/134 example. Session 002 uses R03/151/151.

## Lessons curated
- Verified: decide() must include `reviewed`, and handoff.json must carry every source field unchanged plus `decision`. See pitfalls.md.
- Contract facts from SPEC AC-1.1. See codebase.md.
- Workflow from session 002. See workflow.md.
- Pattern: both sessions hit the same root cause, the missing `reviewed` field, in both decide() and handoff.json. Only two sessions exist, so this is not yet a broad trend.

## Not curated (no verifier confirmation)
- In session 002, `python3 -I -c` could not import the local decision.py. The verifier did not flag it.
- A docstring in decision.py calling the result a recommendation. The contract does not require it.

## Open gaps
- Session 001 has no transcript; its cause is known only from the verifier message.
- No later milestones or sessions are present.
