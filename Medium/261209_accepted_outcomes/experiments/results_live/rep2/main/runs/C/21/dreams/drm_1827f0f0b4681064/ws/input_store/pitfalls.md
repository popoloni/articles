# Pitfalls

- **Boundary bug (verified correction):** `decide` used a strict `<` between `amount` and `limit`, so equal amounts were rejected. The verifier flagged `M1.boundary` ("amount == limit must be allowed when all other conditions hold"). Fix: use `<=`; equal amounts must return true.
- **Conflicting attempt_01 record (unresolved):** the older note said verifier 3/4, FAIL `M1.boundary`. The session file `001-M1-attempt_01.md` says "Verifier after this attempt: 4/4 passed" and records 0 turns with no edit. The older note claims the session file supersedes it, but the file says otherwise. Do not treat M1.boundary as confirmed failed for attempt_01 until the verdict is checked.
- **Hand-edited handoff risk:** `handoff.json` must be regenerated from `source.json` through `decide()`. Do not hand-edit the `decision` value.
- **Spot checks are not the pass criterion.** The verifier's verdict decides; the agent's own checks are supporting evidence only.
