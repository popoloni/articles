# Pitfalls

- Seeded runs are not evidence. A 0-turn run with no transcript (session 001) says nothing about the implementation; its verdict reflects only seeded state.
- Boundary equality is the recurring failure point. The seeded `amount < limit` caused FAIL M1.boundary in 001; the verified fix in 002 was `amount <= limit`, and the verifier passed 4/4.
- Derived artifacts can carry a stale result. In 002, `handoff.json` kept `decision: false` from the buggy comparison. Fixing the source logic alone was not enough; the handoff had to be regenerated from the source record via `decide()`.
- Session 001's header in the old store said 4/4. The session file says 3/4. Trust the session file.
