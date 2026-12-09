# Pitfalls

- Missing `fresh` check in `decide()` (carried from prior store, attempt_02, verifier 7/7 after fix): the starting `decide()` checked `amount <= limit`, `authorized`, and `reviewed` but omitted `fresh`.
- Stale handoff (carried from prior store, attempt_02): `handoff.json` had `version` 2 while `source.json` had 3. Fixed by regenerating the handoff from `source.json`.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`. Do not hand-edit individual fields.
- Keep the inclusive comparison `amount <= limit` (AC-1.1: equality allowed).
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts.
