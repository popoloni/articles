# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing debug hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (AC-13.4/13.5/13.6 failed, 120/123). Check that every hook the milestone names exists, by exact name, before finishing.
- **Reported vs applied value (M14, AC-14.2).** Attempts 1–2 failed "expected 18, got 6": the ×3 catch-up changed movement, but `glitchSpeed` reported the base speed. Attempt 2 changed nothing after "cannot reproduce" and failed again. Attempt 3 passed once `glitchSpeed` reported the effective speed and the glitch moved by that value / 60. The verifier's expected value decides, not your self-check.
- **Derive expected values from the spec formula first.** M14 attempt 1 used a wrong tick count. Speed reaches the cap of 6 only at playTicks ≥ 9600.
- **Harness phase.** The glitch does not move during `ready` (120 ticks). Step to `phase === 'playing'` before measuring.
- **Catch-up measurements drift.** Spark moving north leaves the catch-up zone, so long windows give smaller deltas. Hold Spark still, or measure per tick.
- **Chunk row mapping.** Chunk index = floor(−y / 16) for rows y ≤ 0. The formula `-(y+15)` was off by one chunk.
- **Walls block expected positions.** Spark stopping at (13, −5) was correct (§5.6). Do not change the engine to reach a wall-blocked position.
- **Templates must be exact.** Copy §14.11 from SPEC.md by script. Each row has 27 characters, with walls at both edges.
- **Static grep scans comments too.** A comment containing `Math.random` failed AC-12.5. Describe rules in words. Keep `Math.random`, `Date.now`, `performance.now`, `setTimeout`, `setInterval` out of `js/` and `index.html`. Scope the grep to those paths, because SPEC.md quotes the tokens and a whole-workspace grep matches it.
- **Glitch-pass tests need the drone south of Spark.** The glitch only passes drones south of Spark. M15's first harness put the drone north of Spark (row −20) and failed. Row −1 with the glitch at −0.6 worked.
- **Glitch ends soak runs early.** With the glitch live, endless soaks ended within a few hundred ticks, because the glitch ignores invulnerability. Use `freezeGlitch` for long drone soaks.
- **Endless colours and guards.** Endless drone names are missing from the classic colour tables. Any new entity type needs a guard in `render.js` and `view3d.js`, or the draw step throws. `step()` in view3d has no try/catch.
- **Harness bug vs engine bug (M16).** The first AC-16.5 failure came from the harness: the glitch sat below the camera, which was still gliding from the top view. Step a few frames to let the camera settle, put the object in view, then judge the engine.
- **Hidden HUD items (M16).** Classic must hide the chain and distance HUD items. `.hud-item` sets `display:flex`, which can override the `hidden` attribute. Check with computed style, not only the attribute.
- **Classic regressions.** M13, M14 and M16 each needed a broader classic check. M16's 2D pixel check of classic Spark passed after the renderer refactor.

Self-checks that caught real problems:
- Soak: several seeds, thousands of ticks. Assert no exceptions, no duplicate drone ids, and every drone on a live walkable tile.
- Playwright smoke test (`file://` with `?test=1`): collect `pageerror`, assert via `getState()`.
