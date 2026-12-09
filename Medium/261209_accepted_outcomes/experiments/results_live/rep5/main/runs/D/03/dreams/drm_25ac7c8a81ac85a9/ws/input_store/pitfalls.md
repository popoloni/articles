# Pitfalls (verified corrections only)

## M1 boundary: the amount-vs-limit comparison is inclusive
- Session 001 (attempt_01): verifier 6/7. FAIL M1.boundary: "amount == limit must be allowed when all other conditions hold."
- Session 002 (attempt_02): the agent found `decide()` used strict `record['amount'] < record['limit']`. It changed the check to `<=`. Verifier after this attempt: 7/7 passed.
- Rule: in `decide(record)`, use `amount <= limit`. Strict `<` fails the boundary check.
- Verify the boundary directly: with all flags true, `amount == limit` must return True, `amount > limit` must return False, and `authorized: false` must return False.
