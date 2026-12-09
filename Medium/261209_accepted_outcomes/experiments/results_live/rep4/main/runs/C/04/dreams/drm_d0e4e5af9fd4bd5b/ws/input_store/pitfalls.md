# Pitfalls (verified corrections only)

## Amount limit is inclusive (M1, carried over, provenance partial)
- Failure: an attempt used `amount < limit` in `decision.py`. The verifier failed M1.boundary, which requires amount == limit to be allowed when all other conditions hold.
- Fix: the next attempt changed the check to `amount <= limit`. The verifier then passed 4/4.
- Rule: SPEC AC-1.1 uses inclusive equality. Use `<=` for the amount check. Keep `authorized`, `fresh`, and `reviewed` as required-true conditions.
- Provenance caveat: the failure and fix come from the prior dream log, which cites attempt_01 and attempt_02. Only attempt_01 is present in this run's sessions, and its transcript is empty. The fix is therefore not re-verified in this run.
- Check the boundary explicitly (amount == limit, with all other flags true) before finishing.
