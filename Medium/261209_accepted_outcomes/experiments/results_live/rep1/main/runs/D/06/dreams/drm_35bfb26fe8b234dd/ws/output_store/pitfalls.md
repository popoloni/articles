# Pitfalls (verified corrections only)

## M1 decide() boundary (SPEC AC-1.1)
- Required: `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- Verified pitfall: using strict `amount < limit` rejects `amount == limit`. The verifier flagged this as `M1.boundary` (attempt_01 session file: 6/7, FAIL M1.boundary).
- Verified fix: change `<` to `<=` in decision.py. After this change attempt_02 verified 7/7 (session file header).
- Check cases: amount == limit -> true; amount > limit -> false; reviewed=False -> false; fresh=False -> false; authorized=False -> false.
- The attempt_02 transcript shows decide() already checked all four flags, so the earlier "missing fresh" note is not supported and is dropped.
