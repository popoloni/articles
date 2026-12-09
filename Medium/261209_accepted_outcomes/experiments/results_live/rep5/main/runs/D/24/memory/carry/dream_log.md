# Dream log

## Sources reviewed
- input_store/: codebase.md, pitfalls.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: 0 turns (seeded), verifier 7/7 passed, no failures recorded, transcript empty.
- sessions/002-M1-attempt_02.md: listed in the prior store but NOT present in sessions/ in this batch (1 session only).

## Corrections applied
- attempt_01 verdict is 7/7 per the session file. The prior 6/7 with M1.evidence_fidelity failure is contradicted and removed.
- The 5/7 / M1.evidence_fields and M1.boundary claims have no session support and were removed.
- Lessons drawn from attempt_02 (stale handoff version, missing `fresh` in decide()) cannot be checked against a session in this batch. They are moved to "Pending verification," not curated as lessons.
- Codebase values (R22, 473, 474, EVID-22-v4) are unverified here and not carried as facts.

## Open gaps
- AC-1.3 (no release side effect) unconfirmed; spec text was truncated.
- Attempt_02 session file needed to verify or retire the pending items.
- Session 001 has no transcript, so no codebase or workflow facts can be confirmed from it.
