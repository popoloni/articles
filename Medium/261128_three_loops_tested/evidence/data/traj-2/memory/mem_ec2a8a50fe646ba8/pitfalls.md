# Pitfalls that cost verifier points (M13 to M16)

1. **Missing debug hook crashes criteria (M13; repeated M16).** M13: `S.debug.clearDrones is not a function`. M16 att 1: `S.debug.setChain is not a function`, AC-16.6 failed 141/142 although its own checks passed. Before finishing, grep every hook name the ACs use (`grep -n "setX" SPEC.md js/*.js`) and confirm it is on `sim.debug`. Hooks from 14.10 for later milestones (`givePower`, not yet in code at M16) were not needed; M16 passed 142/142 without them.
2. **Reported value must match the named quantity (M14).** `glitchSpeed` reported base 6 during catch-up; spec `v` includes x3, so 18 was expected. Report the effective rate.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on the empty tile array. Return early when `gameMode === 'endless'`.
4. **Test expectations were wrong, not the sim (M13 to M16).** Derive numbers from the code first.
   - Spark moves before the glitch step; use Spark's post-move `y`.
   - A glitch more than 0.5 away does not kill on the next tick.
   - Pixel tests (M16): a glitch front north of Spark covers Spark's pixel; put it south. Canvas redraws on animation frames; wait ~400 ms before sampling.
   - S template wall at (13, -6); upward move from start stops at y = -5. Pick open tiles.
   - Template count is 7 (S plus A to F).
   - Overload: countdown runs before the eat, so after one eat `ticksLeft` is 360. Spark on the core tile never triggers overload in a short run; step until it does.
   - Freeze the glitch (`freezeGlitch`) in tests not about it; a 600-tick sweeper test died to it (M15).
   - Spark moves ~0.125 tiles/tick (M15): reaching a target takes ~24 ticks; a 20-tick limit failed, 60 passed.
   - A lancer that stops at a wall and re-sights from the far side charges back. That is correct; test the stop directly.
5. **Classic reset after endless (M13).** Only `highScore` (7.11) may differ from a fresh classic state; HUD endless items must hide (M16).
6. **Glitch destroys drones (M15).** A drone the glitch reaches is removed.
7. **Leftover stubs (M15).** A faller block kept an unused `var` and a self-assignment. Re-read each edited block; replace stubs with the exact spec rule.
