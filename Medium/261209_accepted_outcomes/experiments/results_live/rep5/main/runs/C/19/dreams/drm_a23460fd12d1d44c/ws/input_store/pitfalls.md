# Pitfalls (verified corrections only)

## Boundary comparison in decide() (M1)
- Verified failure: attempt_01 verifier reported FAIL M1.boundary. The spec (AC-1.1) requires amount <= limit, and equality must be allowed when authorized, fresh, and reviewed are all true.
- Verified fix: attempt_02 changed the comparison from `amount < limit` to `amount <= limit` in decision.py. Verifier then reported 4/4 passed.
- Lesson: when a spec says "inclusive" or "equality allowed", test the exact-limit case (amount == limit) explicitly, not only the values on either side.
- Verified check that passed: amount == limit returns true; amount above limit, or any of authorized/fresh/reviewed false, returns false.

Not curated (not a verified correction): attempt_02 also regenerated handoff.json from source.json through decide(). The verifier verdict does not isolate this step, so it is not recorded as a lesson.
