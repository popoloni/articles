# Pitfalls (verified corrections only)

## Boundary comparison in the M1 decision function (verified)
- SPEC AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified failure: attempt 01 used `amount < limit` and the verifier failed M1.boundary (3/4).
- Verified fix: attempt 02 changed the comparison to `<=`; verifier passed 4/4.
- Before reporting completion, check: amount == limit (true), amount > limit (false), and each of authorized/fresh/reviewed set to false (false).

## Regenerating derived outputs (verified practice)
- After changing decision logic, regenerate handoff.json by calling decide() on source.json rather than hand-editing it. Attempt 02 did this and confirmed the output (`"decision": true`).

## Housekeeping
- Run Python with PYTHONDONTWRITEBYTECODE=1 to avoid creating __pycache__/ in the workspace (attempt 02 did this). Remove any __pycache__ left behind before finishing.
