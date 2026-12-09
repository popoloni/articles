# Pitfalls (verified corrections only)

## Comparison boundary in `decide(record)` (M1, AC-1.1)

- Verified failure: attempt_01 used `amount < limit`. The verifier failed `M1.boundary`, which requires equality to pass.
- Verified fix: attempt_02 changed the check to `amount <= limit`, keeping `authorized`, `fresh` and `reviewed` unchanged. The verifier then passed 7/7.
- Rule from the spec: `decide` returns true only when `amount <= limit` and all three flags are true. Equality is allowed.
- Check the boundary explicitly (equal, one over, and one flag false) before finishing.

## Handoff file (M1)

- In attempt_02, `handoff.json` was regenerated from `source.json`, with `decision` computed by calling `decide()`. It was not copied from the existing file. The verifier passed after this change. This is one session, so treat it as a working practice, not a proven rule.
