# Pitfalls (verified corrections only)

No verified corrections are available yet. The sessions in this store do not show a corrected mistake: attempt 01 has no transcript and no executor work, and attempt 02 has no session file.

## Open questions (not lessons)
These came from earlier notes. No session confirms them, so they are not recorded as fixes:
- Boundary check in the M1 decision function: notes say the spec requires `amount <= limit` (equality allowed) and that `amount < limit` failed M1.boundary. This is unconfirmed. If it matters, the question can be settled only by the verifier output for each attempt.
- Regenerating derived outputs (e.g. handoff.json): notes say to regenerate it by calling decide() rather than hand-editing. Unconfirmed.
- Housekeeping (PYTHONDONTWRITEBYTECODE=1, removing __pycache__): notes say to do this before finishing. Unconfirmed.

Add an item here only after a session shows a failing verdict followed by a fix and a passing verdict.
