# Open questions

- **Conflicting attempt_01 verdict:** Its session file records 3/4 (FAIL M1.boundary). The prior store recorded 4/4 passed. The file has 0 turns, stop=seeded, and no transcript. Unresolved.
- **R08 carried-forward claim:** The prior store said R08 (amount 234, limit 236) has `decision` true. No session covers R08, so this is unverified and not kept as a lesson.
- **AC-1.3 (release decision is a recommendation only):** Unverified; the spec excerpt was truncated.
- **Verifier `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was seen, and it left no cache.
- **Dropped unverified notes:** the chained-Bash approval note and the helper-file note are not confirmed by any session, so they are not kept as lessons.
- **Coverage:** Two sessions. Only attempt_02 has a transcript, so cross-session patterns are not yet established.
