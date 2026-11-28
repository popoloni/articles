# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing debug hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (120/123). Check every hook the milestone names exists, by name.
- **Reported vs applied value (M14, AC-14.2).** Attempts 1–2 failed "expected 18, got 6": ×3 catch-up moved the glitch but `glitchSpeed` reported base speed. Attempt 2 closed it as "cannot reproduce" and failed again. Attempt 3 reported the effective speed and passed. The verifier's expected value decides, not your self-check.
- **Check harness arithmetic.** Derive expected values from the spec formula first (M14 attempt 1 used a wrong tick count).
- **Harness phase.** The game starts in `ready` (120 ticks) with nothing moving. Step to `phase === 'playing'` before placing Spark or measuring. M17's first break test failed this way.
- **Catch-up measurements drift.** Spark moving north leaves catch-up. Hold Spark still, or measure per tick.
- **Chunk row mapping.** Chunk index = floor(−y / 16) for rows y ≤ 0. `-(y+15)` was off by one chunk.
- **Walls block expected positions.** Spark stopping at (13, −5) was correct (§5.6). Do not change the engine to reach a wall-blocked position.
- **Templates must be exact.** Copy §14.11 from SPEC.md by script. Each row: 27 characters, walls at both edges.
- **Static grep scans comments too.** A comment containing `Math.random` failed AC-12.5. Describe rules in words. Keep `Math.random`, `Date.now`, `performance.now`, `setTimeout`, `setInterval` out of `js/` and `index.html`.
- **Random walks may never trigger a rule.** M17's soaks never fired `chainBroken`. Test it directly: step to `playing`, place Spark on a bit beside an empty tile, face the empty tile, then step up to ~30 ticks (Spark moves 7.5 tiles/s).
- **Classic regressions.** Run a broader classic check before finishing (M15 and M17 did, and passed; M13 and M14 only spot-checked).
- **Draw code and 3D.** `view3d.step()` has no try/catch and its renderers read only classic fields. Endless drone names need guards in `render.js` and `view3d.js` (M15).
- **Glitch-pass tests need the drone south of Spark.** A drone north of Spark (row −20) failed in M15; row −1 with the glitch at −0.6 worked.
- **Glitch ends soak runs early.** The glitch ignores invulnerability. Use `freezeGlitch` for long drone soaks.

Self-checks that caught real problems:
- Soak: several seeds, thousands of ticks, assert no exceptions, no duplicate drone ids, every drone on a live walkable tile.
- Playwright smoke (`file://` with `?test=1`): collect `pageerror` (must be empty), assert via `getState()`.
- New-event scenario (M17 overflow): 7 drones plus a chain near the threshold; check drones destroyed, +100 each, `overflows` +1, chain 0, announcer text.
