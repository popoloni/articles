# Pitfalls

## Verified
- None confirmed by a transcript in this dream. attempt_01 has no transcript; attempt_02's transcript is missing from sessions/.

## Unverified candidate (from the prior store; do not treat as established)
- Boundary: the spec reportedly treats the limit as inclusive (AC-1.1), so `amount <= limit` rather than `<`. Reported as the M1.boundary fix in attempt_02.
- Flags: `authorized`, `fresh`, `reviewed` reportedly all required; each set to False should return False.
- Before finishing, check the exact boundary (amount == limit) and limit + 1 against the spec.
