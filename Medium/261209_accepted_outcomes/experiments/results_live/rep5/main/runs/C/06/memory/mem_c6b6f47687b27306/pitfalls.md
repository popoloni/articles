# Pitfalls (verified corrections only)

## Boundary comparison in the M1 decision function
- SPEC AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified failure (attempt 01 verifier): M1.boundary failed because the check was `amount < limit`, which rejects equality.
- Verified fix (attempt 02): `decision.py` changed to `amount <= limit`. The attempt 02 verifier reported 4/4 passed.
- Before reporting completion, check these cases: amount == limit (true), amount > limit (false), and each of authorized/fresh/reviewed set to false (false).

## Stale derived artifacts
- In attempt 02, `handoff.json` still held `"decision": false` after the logic was fixed. That value was the output of the old bug.
- Verified practice: after changing decision logic, regenerate derived outputs (such as `handoff.json`) by calling the corrected function on the source record. Do not hand-edit them.
- Verify the regenerated file shows the new decision value.

## Housekeeping
- Importing `decision.py` creates `__pycache__/` in the workspace. Remove it before finishing, as attempt 02 did.
