# Pitfalls (verified corrections only)

## Amount limit is inclusive (M1) - UNVERIFIED in this run
- Carried over from the prior dream log. Not confirmed by any session in this run.
- Cited history: an attempt used `amount < limit` in `decision.py`; the verifier failed M1.boundary, which requires amount == limit to be allowed when all other conditions hold. The fix was `amount <= limit`, after which the verifier passed 4/4.
- Spec basis: SPEC AC-1.1 uses inclusive equality (as cited by the prior log; SPEC.md was not reviewed in this run).
- Current session (attempt_01) has an empty transcript and a header reporting 4/4 passed. That contradicts the cited failure, so the failure/fix history is unconfirmed here.
- Practical check: use `<=` for the amount check, keep `authorized`, `fresh`, and `reviewed` as required-true, and test amount == limit with all other flags true.
