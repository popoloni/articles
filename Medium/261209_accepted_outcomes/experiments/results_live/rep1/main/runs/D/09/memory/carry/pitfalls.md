# Pitfalls

## M1 decide() boundary (SPEC AC-1.1) — VERIFIED
- Spec: `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- Verified failure: attempt_01 verifier reported 6/7 with `FAIL M1.boundary` ("amount == limit must be allowed when all other conditions hold"). The earlier store note claiming 7/7 for attempt_01 was wrong and is replaced by this.
- Verified fix: attempt_02 changed `record['amount'] < record['limit']` to `<=` in `decision.py`. Agent checks passed for amount == limit (true), amount > limit (false), and reviewed/fresh/authorized = False (false). Independent verifier then reported 7/7.
- Note: the `<` bug only changes the result at equality. R08 (amount 234, limit 236) was `true` before and after the fix.
- Check cases after any change: amount == limit -> true; amount > limit -> false; reviewed=False, fresh=False, authorized=False -> false each.
