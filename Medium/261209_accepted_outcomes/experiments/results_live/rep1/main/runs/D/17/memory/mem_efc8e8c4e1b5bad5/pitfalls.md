# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed.
- Recommendation only. No release side effect.

## Verified correction (attempt_02, verifier 7/7)
- Final `decide()` gates on all four conditions and keeps `<=`.
- Only the final state is verified. Which gate was missing before the fix is disputed (notes say `fresh`, others say `reviewed`). Do not rely on either claim.
- The attempt_02 transcript is not in the current sessions batch; this entry rests on the prior notes.

## Not supported: "strict < boundary bug"
- No session shows a `<` to `<=` change. Treat the inclusive boundary as a spec requirement to test, not as a past fix.

## Check cases after any change to decide()
- amount == limit (355 vs 355, all flags true) -> true
- amount < limit (354 vs 355, all flags true) -> true
- amount > limit (356 vs 355, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false
