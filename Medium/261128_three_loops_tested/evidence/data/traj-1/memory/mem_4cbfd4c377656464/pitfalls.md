# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (120/123). Check every hook the milestone names exists.
- **Reported vs applied value (M14, AC-14.2).** The ×3 catch-up moved the glitch, but `glitchSpeed` reported base speed. Attempt 2 closed it as "cannot reproduce"; attempt 3 reported the effective speed and passed. The verifier's expected value decides.
- **Derive harness numbers from the spec formula.** M14 attempt 1 used a wrong tick count. Speed reaches its cap of 6 only at playTicks ≥ 9600.
- **Harness phase.** The glitch does not move during `ready` (120 ticks). Step to `playing` first.
- **Catch-up drift.** Moving north leaves catch-up, so long windows shrink deltas. Measure per tick or hold Spark still.
- **Chunk rows.** Chunk index = floor(−y / 16) for y ≤ 0. `-(y+15)` was off by one.
- **Walls block positions.** Spark stopping at (13, −5) is correct (§5.6). Don't change the engine to reach it. Measure from run start (M19).
- **Templates must be exact.** Copy §14.11 by script (27 characters per row, walls at both edges). M20's script compare found 0 mismatches.
- **Static grep scans comments.** A comment with `Math.random` failed AC-12.5. Describe rules in words. Keep banned APIs out of `js/` and `index.html`. Confirm a grep scans a known file before trusting a clean result (M19 brace-glob returned "No files found").
- **Hidden controls.** The D-pad is hidden at desktop width, so Playwright `click` timed out (M19). Fire the handler directly or resize.
- **Harness bugs looked like game bugs (M19).** `bestDistance` sits under `endless`, not top level. Fix the harness first.
- **Draw code.** `step()` in view3d has no try/catch. Guard endless drone names in `render.js` and `view3d.js` (M15).
- **Glitch-pass tests.** The glitch passes only drones south of Spark. M15's drone at row −20 failed; row −1 with the glitch at −0.6 worked.
- **Glitch ends soaks.** With the glitch live, random-input endless games end after ~400 ticks (M20). Use `freezeGlitch` for long games.
- **Event counts look inflated (M20).** `events` is a rolling window of 50, so entries repeat across ticks. Count unique entries before judging the engine.
- **Random input never collects power-ups (M20).** Soaks report `powerups: 0`. Grant them periodically with `givePower`.
- **Determinism checks need the glitch frozen (M20).** Live glitch gave 2 checkpoints; frozen gave the full window.

Self-checks that caught problems:
- Endless soak over several seeds and thousands of ticks: no exceptions, no duplicate drone ids, drones and Spark on live walkable tiles, `topRow ≤ player.y − 40`, discarded rows `null`, score never decreasing (M20 checked all per tick).
- Long frozen-glitch game of 20,000 ticks with power-ups granted (M20).
- Classic regression: title, ready, play, pause, game over, soak (M15, M19).
- Playwright smoke test (`file://` with `?test=1`): collect `pageerror`, assert via `getState()`.
- `node --check` on each edited script (M19, M20).
