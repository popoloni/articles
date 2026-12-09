# Pitfalls (verified only)

## Boundary comparisons (M1.boundary)
- The spec treats the limit as inclusive. Use `<=` for `amount` against `limit`, not `<`.
- Evidence: the attempt_02 store record says the change from `<` to `<=` was followed by a 4/4 verifier pass. The attempt_01 failure report is unverified (its session file shows 4/4), so it is not used as evidence.
- Before finishing, test the exact boundary value (amount == limit) and one value above it (limit + 1).

## Flags
- `authorized`, `fresh`, and `reviewed` are all required. Test each one set to False; the result must be False.
