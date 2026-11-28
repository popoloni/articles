# Milestone status

- **M13** (endless groundwork): 120/123 on attempt 1 (missing `clearDrones`); passed attempt 2.
- **M14** (glitch): PASSED 129/129, attempt 1, 23 turns. Already in `sim.js`.
- **M15** (endless drones): PASSED 136/136, attempt 1, 33 turns. `sim.js` only.
- **M16** (endless views): PASSED 142/142, attempt 1, 31 turns. Rewrote `render.js`, `view3d.js`; HUD ids in `index.html`.
- **M17** (chain and overflow): PASSED 147/147, attempt 1, 34 turns. `overflow()` destroys drones; `onOverflow` hook; announcer shows `Overflow`.
- **M18** (power-ups): PASSED 154/154, attempt 1, 46 turns. Pickups, timer, laser, freeze, bomb in `sim.js`; `onPowerup` hook.
- **M19** (endless shell, spec l.596): PASSED 160/160, attempt 1, 31 turns, 164 s, $0.028.
  - `sim.js`: `E` on title starts endless; Enter on endless game-over returns to title.
  - `main.js`: `sparkrun.bestDistance` load/validate/save; title shows OVERFLOW, E hint, best distance; game-over shows GAME OVER, DISTANCE, SCORE.
  - Playwright from `file://`: zero page errors. `index.html` and CSS unchanged.
- **M20** (endless soak, determinism, timing; spec section 14, AC-20.1–20.4): PASSED 165/165, attempt 1, 21 turns, 129 s, $0.027. No code edits needed. Verified by harness only (see workflow.md).
- **Next:** none listed. M20 is the last milestone in SPEC.md (M13–M20). If a new milestone appears, read its section and criteria first.
