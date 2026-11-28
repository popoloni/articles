# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing debug hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (120/123). Check every hook the milestone names exists, by name.
- **Reported vs applied value (M14, AC-14.2).** Attempts 1–2 failed "expected 18, got 6": the ×3 catch-up moved the glitch but `glitchSpeed` reported the base speed. Attempt 2 closed it as "cannot reproduce" and failed again. Attempt 3 reported the effective speed and passed. The verifier's expected value decides, not your self-check.
- **Harness arithmetic.** Derive expected values from the spec formula first (M14 attempt 1 used a wrong tick count).
- **Harness phase.** The glitch does not move during `ready` (120 ticks). Step to `phase === 'playing'` before measuring.
- **Catch-up drift.** Spark moving north leaves catch-up, so long windows give smaller deltas. Hold Spark still, or measure per tick.
- **Chunk row mapping.** Chunk index = floor(−y / 16) for rows y ≤ 0. The formula `-(y+15)` was off by one chunk.
- **Walls block expected positions.** Spark stopping at (13, −5) was correct (§5.6). Do not change the engine to reach a wall-blocked position.
- **Templates must be exact.** Copy §14.11 from SPEC.md by script. Each row: 27 characters, walls at both edges.
- **Static grep scans comments too.** A comment containing `Math.random` failed AC-12.5. Describe rules in words. Keep `Math.random`, `Date.now`, `performance.now`, `setTimeout`, `setInterval` out of `js/` and `index.html`; scope the grep to those paths.
- **Classic regressions.** M13 and M14 ran only spot checks of M1–M12. Run a broader classic check before finishing.
- **Draw code and 3D.** `step()` in view3d has no try/catch and reads only classic fields. Endless drone names need guards in `render.js` and `view3d.js`.
- **Drone position for glitch tests.** The glitch passes only drones south of Spark. A drone at row −20 north of Spark failed M15; row −1 with the glitch at −0.6 worked.
- **Glitch ends soak runs early.** The glitch ignores invulnerability. Use `freezeGlitch` for long drone soaks.
- **Double effects on one path (M18, self-review).** A bomb path called `explodeBomb()` and then `endPower()`, which also explodes it. Read a helper before calling it again.
- **Test hooks must not leave side effects (M18).** `setPlayer` must clear the trail tile without leaving a fire trail.
- **Pickup approach (M18 harness).** Some pickups have no open tile to the south. Try all four approach directions and skip seeds where none works.
- **Vacuous checks (M18).** A stealth contact test passed without proving anything until tightened. Assert that the outcome changed.

Self-checks that caught real problems:
- Soak: several seeds, thousands of ticks; assert no exceptions, no duplicate drone ids, every drone on a live walkable tile.
- Playwright smoke (`file://` with `?test=1`): collect `pageerror`, assert via `getState()`, and run 2D and 3D render in endless.
- Walk onto a real `P` tile (M18): assert power, `powerup` event, announcer text, and the pickup leaves `pickups`.
- Determinism (M18): the same endless seed run twice gives identical output; a classic run after endless games matches a fresh one.
