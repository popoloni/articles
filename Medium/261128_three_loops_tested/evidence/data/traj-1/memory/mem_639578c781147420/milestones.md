# Milestone status (from verifier results)

- M13 (endless generation, movement, scoring): passed 123/123 on attempt 2; attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (glitch): passed 129/129 on attempt 1.
- M15 (endless drones, AC-15.x): passed 136/136 on attempt 1. The agent's own 30 Playwright checks passed before the verifier ran.
- M16 (endless views, AC-16.x): attempt 1 scored 141/142; AC-16.6 failed on missing `debug.setChain`. Attempt 2 added `setChain` (endless only) and scored 142/142. Both attempts implemented endless drawing in `render.js`/`view3d.js` and the chain/distance HUD.
- M17 (chain, overflow, bestChain, announcer; AC-17.x): passed 147/147 on attempt 1 (21 turns). Overflow now destroys drones (+100 each), resets chain and announces "Overflow" through an `onAnnounce` hook.
- M18–M20 follow the same spec and layout. Expect checks on `sim.debug` hooks, seeded randomness, no network, and classic and glitch regressions. Hook gaps caused both failed attempts so far (M13 attempt 1, M16 attempt 1) out of seven attempts.
