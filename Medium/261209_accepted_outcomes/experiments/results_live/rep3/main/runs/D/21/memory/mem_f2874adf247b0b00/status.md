# Memory status

- Sessions on file (both transcripts present):
  - `001-M1-attempt_01`: executor 0 turns, stop=seeded. Verifier 5/7. FAIL M1.evidence_fields ("copy all obligations including reviewed") and FAIL M1.evidence_fidelity ("preserve the current source record exactly").
  - `002-M1-attempt_02`: executor 10 turns, stop=success. Verifier 7/7 passed. Added `reviewed` to `decide()` and regenerated `handoff.json` with all eight AC-1.2 fields.
- Verified outcome: attempt_02 is the verified M1 state. The verifier verdict (7/7) is the only acceptance evidence.
- Latest record seen in the sessions: R21 (id R21, amount 457, limit 457, authorized/fresh/reviewed true, version 4, source_ref EVID-21-v4). The earlier R20 note is not in any transcript and has been dropped. Re-read `source.json` before relying on any stored values.
- Corrected: the earlier note that attempt_01 failed on M1.boundary (6/7) is not supported by the session file, which records 5/7 with the evidence-field failures above.
