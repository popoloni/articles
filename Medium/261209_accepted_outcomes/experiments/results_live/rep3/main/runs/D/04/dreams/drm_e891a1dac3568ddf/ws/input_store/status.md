# Memory status

- Sources: `sessions/001-M1-attempt_01.md`, `sessions/002-M1-attempt_02.md` (milestone M1: decision function plus evidence handoff).
- Attempt_01: verifier 5/7. Failed M1.evidence_fields and M1.evidence_fidelity. The session file records no boundary failure (see the correction in `pitfalls.md`). The attempt ran 0 turns, so its transcript is empty.
- Attempt_02: verifier 7/7 passed (stop=success, 11 turns). Its fix is the verified correction; see `pitfalls.md`.
- Corrected from the prior store: attempt_01's score was recorded as 6/7 and its failure as M1.boundary. The session header says 5/7, with M1.evidence_fields and M1.evidence_fidelity failing.
- Attempt_02 did not run the hidden verifier itself. The 7/7 result comes from the verifier verdict in the session header.
