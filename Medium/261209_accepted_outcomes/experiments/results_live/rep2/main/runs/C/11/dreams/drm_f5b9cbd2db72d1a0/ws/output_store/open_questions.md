# Open questions

- **Conflicting attempt_01 verdict:** Prior store says 3/4 (FAIL M1.boundary). `sessions/001-M1-attempt_01.md` says 4/4 passed, but it has 0 turns, stop=seeded, and no transcript. Unresolved.
- **attempt_02 evidence missing:** No transcript in `sessions/`, so the `<=` fix, its spot checks, and the 4/4 result cannot be re-checked. Treat the boundary correction as reported, not independently verified.
- **Unverified prior notes, not kept as lessons:** a chained Bash call (`mkdir` + `printf` redirects + run) was held for approval; and helper files should stay out of the workspace. Neither is confirmed by any session here.
- **AC-1.3 (release decision is a recommendation only):** Unverified; the spec excerpt was truncated before it.
- **Verifier `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was seen to leave no cache.
- **R06 stale `decision` claim (false vs true):** Not supported by the sessions; dropped.
- **Dream coverage:** One session, no transcript, so no new cross-session patterns were found.
