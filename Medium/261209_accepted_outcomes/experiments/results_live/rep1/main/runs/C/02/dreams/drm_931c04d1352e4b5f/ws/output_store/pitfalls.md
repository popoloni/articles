# Pitfalls (verified only)

## Boundary comparisons (M1.boundary)
- The spec treats the limit as inclusive. Use `<=` for `amount` against `limit`, not `<`.
- Verifier evidence: attempt_01 failed this check (3/4). attempt_02 passed it after the change (4/4).
- Before finishing, test the exact boundary value (amount == limit) and one value above it.

## Write locations
- In attempt_02, two write attempts went to guessed paths outside the workspace and were denied by permission.
- Run `pwd` first and edit files relative to the confirmed workspace. Do not write scratch files.
