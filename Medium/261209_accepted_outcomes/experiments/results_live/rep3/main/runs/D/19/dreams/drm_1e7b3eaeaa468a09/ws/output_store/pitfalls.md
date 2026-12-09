# Pitfalls

- Strict `<` on the amount check rejects `amount == limit`, which AC-1.1 allows. The memory notes record a verifier FAIL M1.boundary for attempt_01 (disputed, see status.md). The notes also record that changing to `<=` gave a verifier 7/7 in attempt_02; that verdict is not backed by a transcript here.
- Stale handoff: the notes say attempt_02's `handoff.json` kept `decision: false` while `source.json` had amount equal to limit. Recompute `decision` whenever the source changes.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`. Do not hand-edit individual fields.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts.
- Dropped: the "missing `fresh` check" note. No session supports it.
