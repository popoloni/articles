# Pitfalls

- **Boundary bug (verified):** `decide` used a strict `<` between `amount` and `limit`, so equal amounts were rejected. The verifier flagged `M1.boundary` ("amount == limit must be allowed when all other conditions hold"). Equal amounts must return true.
- **attempt_01 verdict (from the session file, which supersedes the older note):** verifier 3/4, FAIL M1.boundary. That attempt ran 0 turns and made no edit, so the failure stands as seeded.
- **Hand-edited handoff risk:** `handoff.json` must be regenerated from `source.json` through `decide()`. Do not hand-edit the `decision` value.
- **Passing the spot checks is not the pass criterion.** attempt_02 ran its own checks, but the verifier's verdict (4/4) decides.
