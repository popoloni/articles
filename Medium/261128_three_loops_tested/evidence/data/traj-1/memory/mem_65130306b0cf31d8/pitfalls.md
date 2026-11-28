# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing debug hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (AC-13.4/13.5/13.6 failed, 120/123). Check every hook the milestone names exists, by name, before finishing.
- **Reported vs applied value (M14, AC-14.2).** Attempts 1–2 failed "expected 18, got 6": the ×3 catch-up was applied to movement but `glitchSpeed` reported the base speed. Attempt 2 changed nothing after "cannot reproduce" and still failed. Attempt 3 passed after `glitchSpeed` reported the effective speed and the glitch moved by that value / 60. The verifier's expected value decides, not your self-check.
- **Check your own harness arithmetic.** Derive expected values from the spec formula first (M14 attempt 1 used a wrong tick count). Speed hits the cap of 6 only at playTicks ≥ 9600.
- **Harness phase.** The glitch does not move during `ready` (120 ticks). Step to `phase === 'playing'` before measuring.
- **Catch-up measurements drift.** Spark moving north leaves catch-up, so long windows give smaller deltas. Hold Spark still, or measure per tick.
- **Chunk row mapping.** Chunk index = floor(−y / 16) for rows y ≤ 0. The harness formula `-(y+15)` was off by one chunk.
- **Walls block expected positions.** Spark stopping at (13, −5) was correct (§5.6). Do not change the engine to reach a wall-blocked position.
- **Templates must be exact.** Copy §14.11 from SPEC.md by script. Each row: 27 characters, walls at both edges.
- **Static grep scans comments too.** A comment containing `Math.random` failed AC-12.5. Describe rules in words. Keep `Math.random`, `Date.now`, `performance.now`, `setTimeout`, `setInterval` out of `js/` and `index.html`. Scope the grep to those paths; SPEC.md quotes the tokens.
- **Classic regressions.** M13 and M14 ran only spot checks of M1–M12. Run a broader classic check before finishing.
- **Draw code and 3D.** `step()` in view3d has no try/catch, and its renderers read only classic fields. Endless drone names are missing from the classic colour tables, so `render.js` and `view3d.js` need guards (M15 added them).
- **Glitch-pass tests need the drone south of Spark.** The glitch only passes drones south of Spark. M15's first harness put the drone north of Spark (row −20) and failed. Row −1 with the glitch at −0.6 worked.
- **Glitch ends soak runs early.** With the glitch live, endless soaks ended within a few hundred ticks (the glitch ignores invulnerability). Use `freezeGlitch` for long drone soaks.

Self-checks that caught real problems:
- Soak: several seeds, thousands of ticks, assert no exceptions, no duplicate drone ids, every drone on a live walkable tile.
- Playwright smoke test (`file://` with `?test=1`): collect `pageerror`, assert via `getState()`.
