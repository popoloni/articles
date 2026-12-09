# Pitfalls (verified only)

## Boundary comparisons (M1.boundary)
- The spec treats the limit as inclusive. Use `<=` for `amount` against `limit`, not `<`. The `<` in the original `decide()` caused the M1.boundary failure.
- Evidence: attempt_02 changed `<` to `<=` and its verifier passed 4/4. attempt_01's header records a 3/4 verdict with FAIL M1.boundary, which is consistent with this bug.
- Before finishing, test the exact boundary value (amount == limit) and one value above it (limit + 1).

## Flags
- `authorized`, `fresh`, and `reviewed` are all required. Test each one set to False; the result must be False.
