# Pitfalls (verified corrections only)

No verified corrections are available from the sessions. The entries below were removed because the only session file either has an empty transcript or contradicts the claim.

## Limit comparison (M1): UNVERIFIED, kept as a spec note only
- Previous note: the boundary failure (`<` vs `<=`) was verified on attempt_01 and fixed on attempt_02. Not supported: attempt_01's session file records 4/4 and no attempt_02 file exists.
- SPEC.md AC-1.1, as cited in the earlier notes, says equality is allowed. Treat `amount == limit` as allowed when implementing `decide()`, and check that case explicitly, since the spec says so, not because a session proved it.

## handoff.json sync (M1): UNVERIFIED
- The earlier note claimed attempt_02 regenerated handoff.json from source.json. No session supports this. Do not rely on it.
- The earlier note that the handoff has no release field (AC-1.3) is a spec reference, not a session finding.
