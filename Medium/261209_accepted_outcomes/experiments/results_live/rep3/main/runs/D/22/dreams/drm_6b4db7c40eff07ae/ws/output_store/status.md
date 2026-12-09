# Memory status

- Sessions on file (both transcripts present):
  - `001-M1-attempt_01`: executor 0 turns, stop=seeded. Verifier 6/7. Only failure: FAIL M1.evidence_fidelity ("preserve the current source record exactly"). (Corrects the earlier 5/7 entry and its M1.evidence_fields claim, which no transcript supports.)
  - `002-M1-attempt_02`: executor 10 turns, stop=success. Verifier 7/7 passed. Changed `decide()` to require `fresh` and regenerated `handoff.json` from `source.json`.
- Verified outcome: attempt_02 is the verified M1 state. The verifier verdict (7/7) is the only acceptance evidence.
- Latest record seen in the sessions: R22 (id R22, amount 473, limit 474, authorized/fresh/reviewed true, version 4, source_ref EVID-22-v4). This replaces the R21 entry, which no session transcript shows. Re-read `source.json` before relying on any stored values.
