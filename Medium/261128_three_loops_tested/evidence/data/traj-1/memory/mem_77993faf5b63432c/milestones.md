# Milestone status (from verifier results)

- M13 (endless generation, movement, scoring): passed 123/123 on attempt 2; attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (glitch): passed 129/129 on attempt 1.
- M15 (endless drones, AC-15.x): passed 136/136 on attempt 1. The agent's own 30 Playwright checks passed before the verifier ran.
- M16 is planned to draw endless tiles in `render.js`/`view3d.js`. M16–M20 follow the same spec and layout; expect checks on `sim.debug` hooks, seeded randomness, no network, and classic and glitch regressions.
