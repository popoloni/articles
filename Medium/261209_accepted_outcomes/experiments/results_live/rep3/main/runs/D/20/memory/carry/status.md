# Memory status

- Sessions on file: `001-M1-attempt_01` only. The memory notes also cite `002-M1-attempt_02` (10 turns, stop=success, verifier 7/7), but no transcript for 002 is in `sessions/`, so that result is unverified here.
- Conflict, unresolved: session 001's header says "Verifier after this attempt: 7/7 passed", while the memory notes record attempt_01 as 6/7 with FAIL M1.boundary. Its transcript is empty (0 turns, stop=seeded). Treat attempt_01's verdict as disputed until a verifier record settles it.
- Latest record cited in notes: R18 (amount 406, limit 406, authorized/fresh/reviewed true, version 3, source_ref EVID-18-v3). It is not in the sessions. Re-read `source.json` before relying on it.
