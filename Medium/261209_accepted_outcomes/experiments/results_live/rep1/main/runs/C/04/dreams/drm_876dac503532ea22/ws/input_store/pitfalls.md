# Pitfalls (verified only)

## Boundary comparisons (M1.boundary)
- The spec treats the limit as inclusive. Use `<=` for `amount` against `limit`, not `<`.
- Verifier evidence: the attempt_01 failure on this check is recorded in the store but conflicts with its session header (see milestones.md). attempt_02 passed it after the change (4/4).
- Before finishing, test the exact boundary value (amount == limit) and one value above it.

## Write locations
- In attempt_02 (per the store note), two write attempts went to guessed paths outside the workspace and were denied by permission.
- Run `pwd` first and edit files relative to the confirmed workspace.
