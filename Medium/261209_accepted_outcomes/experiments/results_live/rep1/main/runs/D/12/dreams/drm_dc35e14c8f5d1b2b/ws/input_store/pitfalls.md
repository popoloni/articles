# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1, as recorded in memory)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- It is a recommendation only ("not a release authorization"). No release side effect.
- Gate on all three flags, not a subset.

## Check cases after any change to decide()
- amount == limit (253 vs 253, other flags true) -> true
- amount < limit (269 vs 270, other flags true) -> true
- amount > limit (254 vs 253) -> false
- authorized=False, fresh=False, or reviewed=False (others true) -> false each

## Open items (not verified)
- The verifier verdict for attempt_01 in sessions/ is 7/7 passed. Earlier notes claimed 6/7 or 5/7 with evidence FAILs. Those notes are not supported by the session file, so do not treat them as lessons.
- Which flag the original code ignored is disputed (`fresh` vs `reviewed`). No transcript in sessions/ settles it.
- Whether the original amount test was `<` is unverified.
