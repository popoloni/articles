# Pitfalls

- **Boundary bug (verified correction):** `decide` used a strict `<` between `amount` and `limit`, so equal amounts were rejected. The verifier flagged `M1.boundary` ("amount == limit must be allowed when all other conditions hold"). Fix: change to `<=`. Verified: attempt_02 changed the line and the verifier returned 4/4 passed.
- **attempt_01 verdict resolved:** `001-M1-attempt_01.md` records "Verifier after this attempt: 3/4 passed" with FAIL `M1.boundary`. The earlier note saying 4/4 was a misreading and is superseded. Attempt_01 had 0 turns (seeded state), so the failure reflects the unfixed `<` code.
- **Hand-edited handoff risk:** `handoff.json` must be regenerated from `source.json` through `decide()`. Do not hand-edit the `decision` value.
- **Spot checks are not the pass criterion.** The verifier's verdict decides; the agent's own checks are supporting evidence only.
