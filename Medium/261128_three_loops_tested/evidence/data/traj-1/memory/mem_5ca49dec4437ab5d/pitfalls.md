# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (120/123). Check every hook the milestone names exists.
- **Reported vs applied value (M14, AC-14.2).** The ×3 catch-up moved the glitch, but `glitchSpeed` reported base speed: "expected 18, got 6". Attempt 2 closed it as "cannot reproduce". Attempt 3 reported the effective speed and passed. The verifier's expected value decides.
- **Derive harness numbers from the spec formula.** M14 attempt 1 used a wrong tick count. Speed reaches its cap of 6 only at playTicks ≥ 9600.
- **Harness phase.** The glitch does not move during `ready` (120 ticks). Step to `playing` first.
- **Catch-up drift.** Moving north leaves catch-up, so long windows shrink deltas. Measure per tick or hold Spark still.
- **Chunk rows.** Chunk index = floor(−y / 16) for y ≤ 0. `-(y+15)` was off by one.
- **Walls block positions.** Spark stopping at (13, −5) is correct (§5.6). Don't change the engine to reach it. Measure motion from run start, before the wall (M19).
- **Templates must be exact.** Copy §14.11 by script; 27 characters per row, walls at both edges.
- **Static grep scans comments.** A comment with `Math.random` failed AC-12.5. Describe rules in words. Keep `Math.random`, `Date.now`, `performance.now`, `setTimeout`, `setInterval` out of `js/` and `index.html`. M19's brace-glob grep returned "No files found"; confirm it scans a known file before trusting a clean result.
- **Hidden controls.** The D-pad is hidden at desktop width, so Playwright `click` timed out (M19). Fire the handler directly or resize.
- **Harness bugs looked like game bugs (M19).** `bestDistance` was read at top level (it sits under `endless`). Fix the harness first.
- **Draw code.** `step()` in view3d has no try/catch. Guard endless drone names in `render.js` and `view3d.js` (M15).
- **Glitch-pass tests.** The glitch passes only drones south of Spark. M15's drone at row −20 failed; row −1 with the glitch at −0.6 worked.
- **Glitch ends soaks.** With the glitch live, endless soaks end within a few hundred ticks. Use `freezeGlitch`.

Self-checks that caught problems:
- Endless soak: several seeds, thousands of ticks; no exceptions, no duplicate drone ids, every drone on a live walkable tile.
- Classic regression: title, ready, play, pause, game over, soak (M15, M19 passed).
- Playwright smoke test (`file://` with `?test=1`): collect `pageerror`, assert via `getState()`.
- `node --check` on each edited script (M19).
