# Open questions

- **Conflicting attempt_01 verdict:** The store records attempt_01 as verifier 3/4 (FAIL M1.boundary). The current session file `sessions/001-M1-attempt_01.md` reports "Verifier after this attempt: 4/4 passed" with 0 turns and stop=seeded, and its transcript is empty. Unresolved; the 3/4 claim is not re-verified by the present session file.
- **attempt_02 evidence missing:** The attempt_02 transcript is not in `sessions/`, so the fix, spot checks, and 4/4 result are carried forward from the prior store and cannot be re-checked here.
- **AC-1.3 (release decision is a recommendation only):** Unverified; the spec excerpt was truncated before it.
- **Verifier's `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was observed to leave no cache.
- **Stale handoff claim (R06, `decision` false vs true):** Not supported by the sessions; dropped.
