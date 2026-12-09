# Open questions

- **attempt_01 verdict:** The session file now records 4/4 passed, which matches the prior store's verdict; the earlier 3/4 FAIL note is no longer supported. The file has 0 turns, stop=seeded, and no transcript, so the verdict is unconfirmed by any work.
- **attempt_02 transcript:** Cited by the store as the source of the `<=` fix and the AC-1.1 quote, but it is not present in sessions/. Re-verify before relying on it.
- **R08 carried-forward claim:** The prior store said R08 (amount 234, limit 236) has `decision` true. No session covers R08, so it is unverified and not kept as a lesson.
- **AC-1.3 (release decision is a recommendation only):** Unverified; the spec excerpt was truncated.
- **Verifier `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was seen, and it left no cache.
- **Dropped unverified notes:** the chained-Bash approval note and the helper-file note are not confirmed by any session, so they are not kept as lessons.
- **Coverage:** One session (attempt_01, no turns). Cross-session patterns cannot be established yet.
