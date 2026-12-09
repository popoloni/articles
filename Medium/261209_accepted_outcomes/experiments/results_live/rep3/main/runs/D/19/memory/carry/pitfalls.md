# Pitfalls

- Strict `<` on the amount check rejects `amount == limit`, which AC-1.1 allows. Verifier verdict for attempt_01: FAIL M1.boundary. attempt_02 changed it to `<=` and the verifier returned 7/7.
- Stale handoff: attempt_02's `handoff.json` still said `decision: false` although `source.json` had amount equal to limit. The decision must be recomputed whenever the source changes.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`. Do not hand-edit individual fields.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts.
- Dropped: the earlier "missing `fresh` check" note. The attempt_02 transcript shows `fresh` already checked, and no session here supports that claim.
