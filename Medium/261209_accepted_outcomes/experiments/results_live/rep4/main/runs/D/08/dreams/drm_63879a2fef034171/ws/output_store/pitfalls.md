# Pitfalls (verified corrections for M1)

## `decide(record)` must use `<=` on the limit (spec AC-1.1)

- Verified: the starting `decision.py` used `record['amount'] < record['limit']`, which rejects the equal case. This is the cause of the `M1.boundary` failure in attempt 01 (verifier 6/7).
- Verified fix (attempt 02): change to `amount <= limit`. The verifier then reported 7/7.
- Spec: `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true.
- Before finishing, test: equal amount (true), one over limit (false), one under limit (true), and each of authorized/fresh/reviewed set to false (false).

## Handoff must be derived from the source record (M1)

- Verified: attempt 02 regenerated `handoff.json` by calling `decide()` on `source.json` and writing the result, rather than hand-editing it.
- Check that `decision` in the handoff agrees with `decide()` on `source.json`.
