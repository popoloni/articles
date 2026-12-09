# Pitfalls

- **Boundary bug (M1.boundary; fix not verified):** `decide` used a strict `<` between `amount` and `limit`, so equal amounts were rejected. The verifier flagged "amount == limit must be allowed when all other conditions hold." The reported fix is `<=`. The 4/4 verdict that followed appears only in carried-forward notes. No session transcript shows the edit or the verdict, so this is not a curated lesson yet.
- **attempt_01 verdict conflict (unresolved):** an older note says verifier 3/4, FAIL `M1.boundary`. The session file `001-M1-attempt_01.md` says "Verifier after this attempt: 4/4 passed" but records 0 turns, 0 s, and no edit. Do not treat either verdict as settled.
- **Hand-edited handoff risk (general practice from notes):** regenerate `handoff.json` through `decide()` rather than hand-editing the `decision` value. No session verified this either way.
- **Spot checks are not the pass criterion (general practice from notes):** the verifier's verdict decides; the agent's own checks are supporting evidence only.
