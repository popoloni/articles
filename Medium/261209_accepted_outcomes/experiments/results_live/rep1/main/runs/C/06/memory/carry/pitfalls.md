# Pitfalls (verified only)

## Boundary comparisons (M1.boundary)
- The spec treats the limit as inclusive. Use `<=` for `amount` against `limit`, not `<`.
- Verified by the attempt_02 verifier (4/4) after this change. The attempt_01 failure is unresolved (see milestones.md), so it is not cited as evidence.
- Before finishing, test the exact boundary value (amount == limit) and one value above it.
