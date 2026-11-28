# Milestone status (from verifier results)

- M13 (endless generation, movement, scoring): passed 123/123 on attempt 2; attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (glitch): passed 129/129 on attempt 1.
- M15 (endless drones, AC-15.x): passed 136/136 on attempt 1. The agent's own 30 Playwright checks passed before the verifier ran.
- M16 (endless views, AC-16.x): attempt 1 scored 141/142; AC-16.6 failed on missing `debug.setChain`. Attempt 2 added `setChain` (endless only) and scored 142/142. Both attempts implemented endless drawing in `render.js`/`view3d.js` and the chain/distance HUD.
- M19 (endless shell: title `KeyE`, best-distance persistence, game-over text, AC-19.x): passed 160/160 on attempt 1. The agent's own 27 checks (AC-19.1 to AC-19.6 plus a classic regression) passed before the verifier ran. No new debug hooks were needed.
- M17, M18 and M20: no session data in this store. Expect the same spec and layout. Checks on `sim.debug` hooks, seeded randomness, no network, and classic and glitch regressions still apply.
- Failed attempts so far (M13 a1, M16 a1) were both missing debug hooks.
