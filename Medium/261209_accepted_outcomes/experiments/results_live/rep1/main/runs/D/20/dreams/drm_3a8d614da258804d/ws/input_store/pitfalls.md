# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed. Recommendation only, no release side effect.

## Boundary check cases (run after any change to decide())
- amount == limit (406 vs 406, all flags true) -> true
- amount < limit (355 vs 355 style, all flags true) -> true
- amount > limit (356 vs 355, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false

## Unverified: strict `<` boundary bug
- Earlier notes say a `<` vs `<=` boundary bug failed the verifier (M1.boundary) and was fixed later. No verified session in this store shows it: the only session file (001) has no transcript and reports the verifier at 7/7. Treat as unconfirmed; do not act on it without checking the current decision.py against AC-1.1.
