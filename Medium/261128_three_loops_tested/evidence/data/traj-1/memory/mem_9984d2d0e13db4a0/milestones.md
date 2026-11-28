# Milestone status (from verifier results)

- M13 (endless generation, movement, scoring): passed 123/123 on attempt 2; attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (glitch): passed 129/129 on attempt 1.
- M15 (endless drones, AC-15.x): passed 136/136 on attempt 1. The agent's own 30 Playwright checks passed before the verifier ran.
- M16 (endless views, AC-16.x): attempt 1 scored 141/142; AC-16.6 failed on missing `debug.setChain`. Attempt 2 added `setChain` (endless only) and scored 142/142.
- M17 (chain scoring, AC-17.x): no verifier result recorded in these notes.
- M18 (power-ups, AC-18.x): passed 154/154 on attempt 1 (32 turns, $0.150). Pickup collection, power timer, laser, freeze, bomb, stealth, fire, magnet, and the `givePower` hook. 3D pickup drawing already existed.
- M19–M20: no sessions recorded yet. Expect checks on `sim.debug` hooks, seeded randomness, no network, and classic and glitch regressions.
- Recorded failed attempts so far: 2 (M13 attempt 1, M16 attempt 1), both hook gaps.
