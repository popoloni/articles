# Pitfalls (curated; only source-checked items kept)

## Boundary comparison in the M1 decision function
- SPEC AC-1.1, as quoted in the store (SPEC.md is not in the workspace): `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Check these cases before reporting completion: amount == limit (true), amount > limit (false), and each of authorized/fresh/reviewed set to false (false).
- Unverified: the store says an attempt 01 verifier failed M1.boundary because the code used `amount < limit`. The session 001 file does not show this (it reports 4/4 and has no transcript). Treat as a risk to test, not as a confirmed bug.

## Stale derived artifacts
- The store reports that `handoff.json` kept `"decision": false` after a logic fix. No transcript in sessions/ shows this.
- Practice to apply anyway: after changing decision logic, regenerate derived outputs by calling the corrected function on the source record. Do not hand-edit them, and confirm the regenerated value.

## Housekeeping
- Importing `decision.py` creates `__pycache__/` in the workspace. Remove it before finishing.
