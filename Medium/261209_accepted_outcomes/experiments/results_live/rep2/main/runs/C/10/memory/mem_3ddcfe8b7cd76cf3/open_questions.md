# Open questions

- **Conflicting attempt_01 verdict:** The prior store records attempt_01 as verifier 3/4 (FAIL M1.boundary). The session file `sessions/001-M1-attempt_01.md` reports "Verifier after this attempt: 4/4 passed" with 0 turns and stop=seeded, and its transcript is empty. Unresolved.
- **attempt_02 evidence missing:** Its transcript is not in `sessions/`, so the `<=` fix, spot checks, and 4/4 result cannot be re-checked. Treat the boundary correction as reported, not independently verified, until a session shows it.
- **AC-1.3 (release decision is a recommendation only):** Unverified; the spec excerpt was truncated before it.
- **Verifier's `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was observed to leave no cache.
- **Stale handoff claim (R06, `decision` false vs true):** Not supported by the sessions; dropped.
- **Sessions mined:** Only one session was provided, and it has no transcript, so no new cross-session patterns were found in this dream.
