# Pitfalls (verified corrections only)

## Limit comparison must include equality (M1)
- Verified chain: attempt_01 verifier 3/4, FAIL M1.boundary. attempt_02 changed `amount < limit` to `amount <= limit` in decision.py. Verifier then passed 4/4.
- SPEC.md AC-1.1 allows equality. Check the boundary case amount == limit (R12: 304 vs 304) and make sure it returns true when the other checks pass.

## Stale handoff.json decision (M1)
- handoff.json held `"decision": false`, the output of the old `<` comparison. After the fix, regenerating it from source.json via decide() gave `true`, and the attempt then passed 4/4.
- This was observed only together with the comparison fix. It is not separately verified, so re-derive handoff.json after any change to decide().

## Excluded (unverified, not lessons)
- Housekeeping (PYTHONDONTWRITEBYTECODE=1, removing __pycache__): appears in attempt_02 but no verifier result isolates it.
