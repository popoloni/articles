# Pitfalls (verified corrections only)

## Verified: inclusive limit comparison in decide() (M1)
- Spec AC-1.1 (as quoted in the prior store): amount <= limit is allowed when authorized, fresh and reviewed are all true.
- Verified failure: attempt_01 verdict 3/4, FAIL M1.boundary. The code used `amount < limit`, so amount == limit was rejected.
- Verified fix: attempt_02 changed the comparison to `<=`. Its verdict: 4/4 passed.
- Lesson: when a spec says a limit is inclusive, use `<=` and test the exact-limit case (amount == limit) explicitly.

## Not verified
- attempt_02 regenerated handoff.json from source.json. The verdict covers the whole attempt and does not isolate this step, so no conclusion is drawn about it.
- During that run the harness reported handoff.json changed on disk after it was written. Cause not established.
