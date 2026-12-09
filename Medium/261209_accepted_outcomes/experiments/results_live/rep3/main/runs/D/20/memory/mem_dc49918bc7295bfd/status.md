# Memory status

- Sessions on file (both transcripts present):
  - `001-M1-attempt_01`: executor 0 turns, stop=seeded. Verifier 6/7. FAIL M1.boundary ("amount == limit must be allowed"). The earlier note claiming a 7/7 header was wrong; the file itself says 6/7.
  - `002-M1-attempt_02`: executor 11 turns, stop=success. Verifier 7/7 passed. Changed the amount check to `<=`.
- Verified outcome: the M1 boundary fix (`<=`) is the correction that passed the verifier.
- Latest record in the sessions: R20 (amount 438, limit 440, authorized/fresh/reviewed true, version 4, source_ref EVID-20-v4). The older R18 note is superseded. Re-read `source.json` before relying on any stored values.
