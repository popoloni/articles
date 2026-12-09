# Pitfalls (verified corrections only)

## Boundary comparison in the M1 decision function
- Spec AC-1.1 says equality is allowed: `decide(record)` must return true when `amount == limit` and `authorized`, `fresh`, and `reviewed` are all true.
- The M1.boundary check failed in an earlier verifier run (see milestones.md for the conflicting attempt 01 record).
- Recorded fix: attempt 02 changed `amount < limit` to `amount <= limit` in `decision.py`. The attempt 02 verifier then reported 4/4 passed (per milestone notes).
- Before reporting completion, check boundary cases: amount == limit, amount > limit, and each failed evidence flag.

## Hand-written decision values
- Attempt 02 found `handoff.json` containing a hand-written `decision`. It regenerated the file from `source.json`, with the decision computed by `decide()`.
- The verifier passed after this change. This is recorded only in the attempt 02 notes. It is not a separate verified fix.
- Do not hand-write `decision` values in handoff files. Generate them from `decide()`.
