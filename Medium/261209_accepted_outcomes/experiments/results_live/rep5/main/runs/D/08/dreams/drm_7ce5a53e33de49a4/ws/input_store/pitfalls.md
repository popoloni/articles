# Pitfalls (verified corrections only)

## No verified correction yet
- No correction in the current sources is backed by a transcript. The only session on file, sessions/001-M1-attempt_01.md, has 0 executor turns and no transcript. Its verifier verdict is 7/7 passed.

## Candidate: strict vs inclusive amount check (unverified)
- The prior store claimed `decide()` used `<` where the spec requires `<=`, with a fix verified in a session 002 that is not in sessions/. Nothing on file confirms this.
- The prior store's session 001 verdict (6/7, FAIL M1.boundary) contradicts the session file (7/7). Treat the boundary claim as unconfirmed until a transcript shows the defect and the fix.
- If a future session shows amount == limit returning false, test that boundary explicitly before relying on it.
