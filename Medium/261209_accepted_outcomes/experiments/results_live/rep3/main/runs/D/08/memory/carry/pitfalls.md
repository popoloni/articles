# Pitfalls

- Reported stale handoff (unverified here): fixing `decision.py` alone left `handoff.json` with `decision: false`. Regenerate `handoff.json` from `source.json` after any change to the function.
- The agent's own in-memory checks passing is not evidence. Pass/fail comes from the verifier's verdict, which includes hidden tests the agent did not run.
- Dropped as unsupported (do not restore without evidence): claims that `decide()` ignored `fresh`, and a `handoff.json` version 0 vs 1 mismatch.
