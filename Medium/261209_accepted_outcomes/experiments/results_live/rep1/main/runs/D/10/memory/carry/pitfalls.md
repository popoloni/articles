# Pitfalls

## M1 decide() contract (SPEC AC-1.1) — VERIFIED
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- It is a recommendation only (docstring: "not a release authorization"). It has no release side effect.
- Verified fix (attempt_02, independent verifier 7/7): `decision.py` was rewritten so that `reviewed` is checked (the prior version ignored it) and the amount test is `<=`.
- Check cases after any change:
  - amount == limit (253 vs 253) -> true
  - amount > limit (254 vs 253) -> false
  - reviewed=False, fresh=False, authorized=False -> false each

## Unresolved: earlier `<` claim
- Earlier store notes said the original bug was `<` instead of `<=`. No transcript shows the original `<` code. The attempt_02 transcript shows the original ignored `reviewed`.
- Treat "`<` was the bug" as UNVERIFIED. Do not rely on it. The check cases above are what matter.
