# Pitfalls (verified corrections only)

## Amount limit is inclusive (M1, carried over, NOT re-verified this run)
- Prior failure: an attempt used `amount < limit` in `decision.py`. The verifier failed M1.boundary, which requires amount == limit to be allowed when all other conditions hold.
- Prior fix: the check was changed to `amount <= limit`, and the verifier then passed 4/4.
- Rule: SPEC AC-1.1 uses inclusive equality. Use `<=` for the amount check. Keep `authorized`, `fresh`, and `reviewed` as required-true conditions.
- Provenance caveat: the failure and fix are cited from a prior dream log. The only session in this run (attempt_01) has an empty transcript and a header reporting 4/4 passed. That contradicts the claimed failure, so the correction is unconfirmed here.
- Before finishing, check the boundary explicitly (amount == limit, all other flags true).
