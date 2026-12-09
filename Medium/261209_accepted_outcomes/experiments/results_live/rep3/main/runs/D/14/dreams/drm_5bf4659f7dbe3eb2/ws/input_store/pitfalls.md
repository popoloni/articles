# Pitfalls

- Boundary bug (from earlier store note, verifier attempt_01 6/7 FAIL M1.boundary; fix in attempt_02 to `amount <= limit`, verifier 7/7). The attempt_01 session file in this dream now records 7/7, which conflicts with that note, so this is not re-verified here. Keep the inclusive comparison, and re-check against the verifier before relying on it.
- Stale decision (from earlier store note): fixing `decision.py` alone leaves `handoff.json` with the old `decision`. Regenerate `handoff.json` after any change to `decide()`.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`; do not reuse older values.
- The agent's own checks are not evidence. Pass/fail comes from the verifier verdict only.
