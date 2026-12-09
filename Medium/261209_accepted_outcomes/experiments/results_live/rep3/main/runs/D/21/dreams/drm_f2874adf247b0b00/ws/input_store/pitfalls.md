# Pitfalls

- Strict `<` on the amount check rejects `amount == limit`, which AC-1.1 allows. Verified: attempt_01 failed the verifier 6/7 on M1.boundary.
- Verified fix: changing to `<=` passed the verifier 7/7 in attempt_02.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`. Do not hand-edit individual fields.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts. (attempt_02 reported its checks passing but stated it was not confirmed against the verifier.)
- Dropped as unsupported by the sessions: the "stale handoff with decision false" note and the "missing `fresh` check" note.
