# Pitfalls

- Boundary bug (verified): `decide()` used `amount < limit`, so amount == limit returned false. Verifier attempt_01: 6/7, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). Fixed in attempt_02 by changing it to `amount <= limit`; verifier 7/7.
- Stale decision (verified): fixing `decision.py` alone leaves `handoff.json` with the old `decision`. In attempt_02 the handoff showed `decision: false` for R12 until it was regenerated.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`; do not reuse older values.
- The agent's own checks are not evidence. attempt_02 noted it had not run the hidden tests; pass/fail comes from the verifier verdict.
