# Pitfalls

## Verified corrections
- None. The only session in this batch (001) has an empty transcript and records no change, fix, or verifier failure that could be checked.

## Open questions (not lessons)
- Boundary comparison: an earlier store reported a verifier failure on a `<` vs `<=` check at M1.boundary. Session 001's header says 4/4 passed, and no transcript confirms either result. Settle this from the spec text, not from this note.
- Handoff: an earlier store reported a handoff.json change flagged after writing (session 002, absent here). Unconfirmed.
