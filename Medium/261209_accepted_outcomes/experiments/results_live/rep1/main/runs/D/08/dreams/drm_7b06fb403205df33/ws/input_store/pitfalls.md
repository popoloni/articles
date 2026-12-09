# Pitfalls

## M1 decide() boundary (SPEC AC-1.1)
- Required: `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- Likely pitfall: strict `amount < limit` rejects `amount == limit`. Earlier notes say the verifier flagged this as `M1.boundary`, but the only session file in this batch (attempt_01) reports 7/7 with no transcript, so this is NOT confirmed here. Treat as a check to run, not a verified fix.
- Check cases: amount == limit -> true; amount > limit -> false; reviewed=False -> false; fresh=False -> false; authorized=False -> false.
- Unsupported notes dropped: "missing fresh check" (the transcript shows all four flags checked).
