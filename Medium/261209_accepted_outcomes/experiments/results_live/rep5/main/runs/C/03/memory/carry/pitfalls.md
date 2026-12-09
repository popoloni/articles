# Pitfalls (verified corrections only)

## Boundary comparison in the M1 decision function
- Verified failure: attempt 01 verifier check M1.boundary failed. The spec
  (AC-1.1) says equality is allowed: `decide(record)` must return true when
  `amount == limit` and `authorized`, `fresh`, and `reviewed` are all true.
- Verified fix: attempt 02 changed `amount < limit` to `amount <= limit` in
  `decision.py`. The verifier then passed 4/4.
- Check boundary cases (amount == limit, amount > limit, failed evidence flags)
  before reporting completion.

## Hand-written decision values
- Attempt 02 found `handoff.json` containing a hand-written `decision`. It
  regenerated the file from `source.json` with the decision computed by `decide()`.
  The verifier passed after this change. The change is recorded as part of the
  verified attempt, not as a separate fix.
