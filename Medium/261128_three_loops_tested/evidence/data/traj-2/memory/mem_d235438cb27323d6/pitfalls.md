# Pitfalls that cost verifier points (M13 to M15)

1. **Reported value must match the named quantity (M14).** `glitchSpeed` reported base speed 6 during catch-up; spec `v` includes x3, so 18 was expected. Store the effective rate in the reported field. Check what a named field reports, not only what the sim does.
2. **Missing debug hook crashes criteria (M13).** `S.debug.clearDrones is not a function`. Before finishing, grep every hook name the spec or verifier uses (`setDrone`, `spawnDrone`, `clearDrones`, ...) and confirm it exists on `sim.debug`.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on the empty tile array. Return early when `gameMode === 'endless'`.
4. **Test expectations were wrong, not the sim (M13 to M15).** Derive numbers from the code first.
   - Spark moves before the glitch step; use Spark's post-move `y`.
   - A glitch more than 0.5 away does not kill on the next tick. Read Spark's position first.
   - S template wall at (13, -6); upward move from start stops at y = -5. Pick open tiles.
   - Template count is 7 (S plus A to F).
   - Overload: countdown runs before the eat, so after one eat `ticksLeft` is 360.
   - Freeze the glitch (`freezeGlitch`) in tests not about it; a 600-tick sweeper test died to it (M15).
   - Spark moved about 0.125 tiles/tick (M15): reaching a target takes ~24 ticks; a 20-tick limit failed, 60 passed.
   - A lancer that stops at a wall and re-sights from the far side charges back. That is correct; test the stop directly.
   - Spark starting on the core tile never triggers overload in a short run; step until it does.
5. **Classic reset after endless (M13).** Only `highScore` (spec 7.11) may differ from a fresh classic state.
6. **Glitch destroys drones (M15).** A drone the glitch reaches is removed.
7. **Leftover stubs (M15).** A faller block kept an unused `var` and a self-assignment. Re-read each edited block; replace stubs with the exact spec rule.
