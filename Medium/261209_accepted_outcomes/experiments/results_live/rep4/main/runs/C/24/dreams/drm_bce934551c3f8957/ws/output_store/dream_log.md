# Dream log

## Sources reviewed
- input_store/ (4 files: pitfalls.md, workflow.md, codebase.md, dream_log.md).
- sessions/: 001-M1-attempt_01.md and 002-M1-attempt_02.md.

## Corrections found
- attempt_01: verifier 3/4, FAIL M1.boundary (amount == limit must be allowed). Cause: strict `<`.
- attempt_02: changed to `<=`, regenerated handoff.json, verifier 4/4 PASS. This is a verified FAIL then PASS on the same check, so the held-out inclusive-limit lesson is now curated in pitfalls.md.
- The handoff regeneration method is curated too, since attempt_02 shows it and it passed; it is flagged as single-session evidence.

## Stale or contradicted entries corrected
- workflow.md said attempt_01 had a 4/4 header and an empty transcript. The session file says 3/4 with a FAIL. Replaced.
- Notes about "3/4 FAIL with no session file" and "attempt_02 4/4 with no session file" are now supported by the session files and are recorded as such.
- dream_log.md's earlier claim that attempt_01 passed 4/4 is withdrawn.

## Open items
- Verifier verdicts for future attempts remain pending until session files state them.
- Spec and AC wording beyond AC-1.1 and AC-1.3 is not curated; check SPEC.md in the workspace.
