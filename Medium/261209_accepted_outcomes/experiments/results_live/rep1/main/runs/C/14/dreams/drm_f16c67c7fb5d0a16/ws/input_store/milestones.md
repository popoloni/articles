# Milestone M1 (release-decision recommendation)

## Status by evidence
- Only one session is present: sessions/001-M1-attempt_01.md. It has 0 turns, stop=seeded, and an empty transcript. It provides no evidence about the code.
- Its header says "Verifier after this attempt: 4/4 passed". The older store said it reported 3/4 with FAIL M1.boundary. These conflict; the file as present says 4/4. Neither verdict is confirmed by a transcript.
- The store cites sessions/002-M1-attempt_02.md (11 turns, 4/4 passed). That file is NOT in sessions/. Its claims are unverified here and should be re-checked against the transcript when it is available.
- Current M1 status: unverified. Do not treat it as passing without a session transcript that shows it.

## Spec facts (quoted from SPEC.md as read in a prior attempt; SPEC.md itself is not present)
- AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.3: `decide()` has no release side effect.
- Source record for R12: amount 304, limit 304, all flags true, version 2, source_ref EVID-12-v2.
