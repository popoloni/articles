# Pitfalls (verified only)

## Boundary comparisons (M1.boundary)
- The spec treats the limit as inclusive. Use `<=` for `amount` against `limit`, not `<`.
- Evidence: attempt_02 changed `<` to `<=` and the verifier passed 4/4 afterward. The attempt_01 failure on this same check is consistent with the `<` bug.
- Before finishing, test the exact boundary value (amount == limit) and one value above it (limit + 1).

## Flags
- `authorized`, `fresh`, and `reviewed` are all required. Test each one set to False; the result must be False.
