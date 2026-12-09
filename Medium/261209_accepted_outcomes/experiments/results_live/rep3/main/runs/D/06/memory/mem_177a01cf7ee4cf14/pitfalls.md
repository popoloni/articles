# Pitfalls (verified)

- Boundary bug: `decide()` used `amount < limit`, so amount == limit returned false. attempt_01 failed `M1.boundary` (verifier 6/7). attempt_02 changed it to `amount <= limit`, and the verifier passed 7/7.
- Stale handoff: after the function was wrong, `handoff.json` kept `decision: false`. Fixing `decision.py` alone does not update the handoff. Regenerate `handoff.json` from `source.json` after any change to the function.
- The agent's own in-memory checks passed, but it did not run the verifier's hidden tests. Rely on the verifier verdict for pass/fail.
- Removed as unsupported: earlier claims that `decide()` ignored `fresh`. The attempt_02 transcript shows `fresh` was already checked, and attempt_02 did not add it.
- Removed as unsupported: the `handoff.json` version 0 vs 1 mismatch. Both files show version 1 in the transcript.
