# Pitfalls (verified corrections only)

No verified corrections are recorded yet.

## Candidate, not verified: boundary comparison in decide() (M1)
- The spec (AC-1.1, as quoted in the prior store) requires amount <= limit, with equality allowed when authorized, fresh, and reviewed are all true.
- The prior store claimed a verifier failure (M1.boundary) fixed by changing `<` to `<=`. The only session present (attempt_01) has a verdict line of 4/4 passed and an empty transcript, so this claim is not confirmed.
- Practical note only: test the exact-limit case (amount == limit) explicitly when the spec says "inclusive". Promote to a verified correction only if a session verdict shows the failure.

Not curated: a claim that attempt_02 regenerated handoff.json. No verdict isolates this step.
