# Pitfalls (verified corrections only)

## Boundary comparison in decide()
- Verifier check M1.boundary failed in attempt_01: amount == limit must return true when the other conditions hold.
- Cause: decide() used a strict `amount < limit`.
- Verified fix (attempt_02, verifier 7/7): use `amount <= limit`. Keep the authorized, fresh, and reviewed checks unchanged.
- Spot checks that passed: equal amount with all flags true -> True; amount one above limit -> False; unauthorized -> False.
- Lesson: when a spec says "equality allowed", test the exact boundary value explicitly before finishing.

## Handoff consistency
- In attempt_02, handoff.json was regenerated from source.json plus the decision result, rather than hand-edited. The verifier passed after that change.
- Lesson: derive handoff output from the source record and the decision function so the two stay in sync.
