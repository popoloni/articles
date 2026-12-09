# Pitfalls

- Reported boundary bug (unverified here): `decide()` used `amount < limit`, so amount == limit returned false. The previous store says this failed `M1.boundary`. The present session file does not show it, so confirm against the verifier verdict before relying on it.
- Reported stale handoff (unverified here): fixing `decision.py` alone left `handoff.json` with `decision: false`. Regenerate `handoff.json` from `source.json` after any change to the function.
- The agent's own in-memory checks passing is not evidence. Pass/fail comes from the verifier's verdict, which includes hidden tests the agent did not run.
- Dropped as unsupported (do not restore without evidence): claims that `decide()` ignored `fresh`, and a `handoff.json` version 0 vs 1 mismatch.
