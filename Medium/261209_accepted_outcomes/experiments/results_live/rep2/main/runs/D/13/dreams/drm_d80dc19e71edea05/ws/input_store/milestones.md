# Milestone status: M1 (release-decision recommendation)

- Verified state: M1 passed 7/7 in the verifier verdict recorded for attempt_02 (session transcript 002-M1-attempt_02.md, header).
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed; all four conditions are required.
- Attempt_01 (sessions/001-M1-attempt_01.md): executor 0 turns, stop=seeded, no work done. Verifier verdict 6/7, failing M1.boundary (amount == limit must be allowed). This is a failure record, not evidence of a pass.
- Attempt_02 (sessions/002-M1-attempt_02.md): 10 turns, stop=success, verifier 7/7. Starting code had `amount < limit` (the boundary bug); `authorized`, `fresh`, `reviewed` were already checked. `handoff.json` had `decision: false` against `source.json` values that yield true.
- Superseded: earlier store notes claiming `fresh` was missing from `decide()`, `handoff.json` version was 1, and attempt_01 scored 6/7 with M1.evidence_fidelity or 5/7 with evidence_fields are not supported by the transcripts and have been removed.
