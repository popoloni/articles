# Pitfalls

- Missing `fresh` check in `decide()` (verified): session 002 started with a `decide()` that checked `amount <= limit`, `authorized`, and `reviewed` but omitted `fresh`. The verifier passed the corrected version 7/7.
- Stale handoff (verified): session 002's `handoff.json` had `version` 2 while `source.json` had 3. Fixed by regenerating the handoff from `source.json`.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`. Do not hand-edit individual fields.
- Keep the inclusive comparison `amount <= limit` (AC-1.1: equality allowed).
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts.
