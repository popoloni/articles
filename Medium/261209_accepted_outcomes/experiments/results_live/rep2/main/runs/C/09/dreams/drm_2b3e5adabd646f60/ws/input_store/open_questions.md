# Open questions

- **Stale handoff claim (R06, `decision` false vs true):** Not supported. Both sessions concern record R08, and the `decision` value was already true before attempt_02. Dropped as unverified.
- **AC-1.3 (release decision is a recommendation only):** Unverified. The spec excerpt in attempt_02 was truncated before AC-1.3.
- **Verifier's `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was observed to leave no cache.
- **Full verifier coverage:** The verifier's hidden tests are not visible. Whether 4/4 covers every check is not shown.
- **Attempt_02 regeneration of `handoff.json`:** Done, but whether the verifier required it is not shown. The verifier passed.
