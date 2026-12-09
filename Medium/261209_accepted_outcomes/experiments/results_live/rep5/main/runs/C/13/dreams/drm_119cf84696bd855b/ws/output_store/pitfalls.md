# Pitfalls (verified corrections only)

## Limit comparison at the boundary (M1): UNVERIFIED
- An earlier note said attempt_01 failed M1.boundary (amount == limit) and attempt_02 changed `amount < limit` to `amount <= limit`. The only session file (attempt_01) shows a 4/4 pass, so the failure and the fix are not verified here.
- Not a verified lesson. If the boundary is checked, compare amount == limit against SPEC.md acceptance criteria directly and confirm with a verifier result.

## Excluded (unverified, not lessons)
- Stale handoff.json decision value (earlier note): observed only alongside the unverified comparison fix. Excluded.
- Housekeeping (PYTHONDONTWRITEBYTECODE=1, removing __pycache__): no verifier result isolates it. Excluded.
