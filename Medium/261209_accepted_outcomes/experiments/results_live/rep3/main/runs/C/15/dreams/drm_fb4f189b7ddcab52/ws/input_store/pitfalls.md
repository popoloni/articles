# Pitfalls

- Limit comparison (verified correction): the prior `decision.py` used `amount < record['limit']`. Verifier 3/4 failed M1.boundary on equal amounts. Attempt_02 changed it to `amount <= record['limit']` and the verifier passed 4/4. Keep equality allowed.
- Handoff consistency: attempt_02 regenerated `handoff.json` from `source.json` via `decide(source)` rather than reusing old values. The verified R14 case (336 <= 338, all flags true) gave `decision: true`. Recompute `decision` from the function each time.
- A 0-turn, seeded run with no transcript (session 001) is not evidence of implementation. Its verdict is a seeded-state check only.
- Local checks are not the verifier's hidden tests. Attempt_02 ran its own boundary checks and stated the hidden verifier was still to run; the verifier's own verdict is the signal.
