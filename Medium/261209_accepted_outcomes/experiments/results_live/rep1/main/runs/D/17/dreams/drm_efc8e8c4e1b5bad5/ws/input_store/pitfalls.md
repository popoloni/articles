# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed.
- Recommendation only. No release side effect.

## Verified correction (attempt_02, verifier 7/7)
- The attempt_02 final `decide()` gates on all four conditions and keeps `<=`.
- Which gate was missing before the fix is disputed. The attempt_02 transcript's own note says `fresh` was ignored. Older notes say `reviewed` was ignored. The pre-fix code is not shown in the transcript, so do not rely on either claim alone.
- Only the final state is verified: all four gates present, verifier 7/7.

## Not supported: "strict < boundary bug"
- No session shows a `<` to `<=` change. The attempt_02 transcript shows `<=` before its edit.
- Treat the inclusive boundary as a spec requirement to test, not as a past fix.

## Check cases after any change to decide()
- amount == limit (355 vs 355, all flags true) -> true
- amount < limit (354 vs 355, all flags true) -> true
- amount > limit (356 vs 355, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false
</content>
