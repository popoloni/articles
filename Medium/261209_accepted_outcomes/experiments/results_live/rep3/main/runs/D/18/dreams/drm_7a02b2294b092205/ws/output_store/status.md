# Memory status

- Sessions in this dream: `001-M1-attempt_01` and `002-M1-attempt_02`. Both files are present. The earlier note that 002 was missing is wrong.
- attempt_01 (session 001): 0 turns, stop=seeded, no transcript. Verifier verdict: 6/7 passed, FAIL M1.boundary (amount == limit must be allowed). The earlier claims of 7/7 and FAIL M1.evidence_fidelity are not in the file and are dropped.
- attempt_02 (session 002): 10 turns, stop=success. Verifier verdict: 7/7 passed. Changed `decide` from strict `<` to `<=` on the amount check and regenerated `handoff.json` from `source.json`.
- Latest record: R18 (amount 406, limit 406, authorized/fresh/reviewed true, version 3, source_ref EVID-18-v3). This supersedes the R15/R16 notes. The record changes between sessions, so re-read `source.json`.
