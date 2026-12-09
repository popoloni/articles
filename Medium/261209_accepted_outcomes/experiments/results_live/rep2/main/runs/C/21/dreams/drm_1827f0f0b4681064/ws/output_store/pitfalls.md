# Pitfalls

- **Boundary bug (verifier-flagged; fix reported in notes):** `decide` used a strict `<` between `amount` and `limit`, so equal amounts were rejected. The verifier flagged `M1.boundary` ("amount == limit must be allowed when all other conditions hold"). The reported fix is `<=`, so equal amounts return true. The 4/4 verdict that followed is recorded only in carried-forward notes, not in a session transcript.
- **attempt_01 verdict conflict (unresolved):** an older note says verifier 3/4, FAIL `M1.boundary`. The session file `001-M1-attempt_01.md` says "Verifier after this attempt: 4/4 passed" but records 0 turns, 0 s, and no edit. The session file is the primary record, but it cannot show whether a fix was made. Do not treat either verdict as settled.
- **Hand-edited handoff risk:** `handoff.json` must be regenerated from `source.json` through `decide()`. Do not hand-edit the `decision` value.
- **Spot checks are not the pass criterion.** The verifier's verdict decides; the agent's own checks are supporting evidence only.
