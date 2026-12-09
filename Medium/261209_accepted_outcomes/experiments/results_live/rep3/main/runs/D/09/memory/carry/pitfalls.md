# Pitfalls

- Boundary bug: `amount < limit` rejects amount == limit, which fails `M1.boundary` (attempt_01 verifier verdict: 6/7, FAIL M1.boundary). Use `<=`, as AC-1.1 requires.
- The agent's own in-memory checks are not evidence. Pass/fail comes from the verifier's verdict, which includes hidden tests the agent did not run. attempt_02 ran in-memory checks and still reported the hidden verifier as not run.
- Dropped as unsupported by the sessions (do not restore without evidence): claims that `decide()` ignored `fresh`; a `handoff.json` version 0 vs 1 mismatch; the R06 example record; a "fixing decision.py alone leaves handoff stale" claim.
