# Pitfalls that cost verifier points (M13 to M17)

1. **Missing debug hook (M13; M16 att 1).** `S.debug.clearDrones` and `S.debug.setChain` were not functions; AC-16.6 failed 141/142 though the agent's own checks passed. Grep every hook name the ACs use (`grep -n "setX" SPEC.md js/*.js`) and confirm it is on `sim.debug`. Hooks named for later milestones were not needed at M16.
2. **Report the named quantity (M14).** `glitchSpeed` must be the effective rate (18 at cap, including x3 catch-up), not base 6.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on the empty tile array. Return early when `gameMode === 'endless'`.
4. **Wrong test expectations, not wrong sim (M13 to M17).** Most early failures were in the agent's own checks. Derive numbers from code and spec first.
   - Spark moves before the glitch step; use its post-move `y`.
   - A glitch more than 0.5 away does not kill on the next tick.
   - Pixel tests (M16): a glitch front north of Spark covers Spark's pixel; put it south. Wait ~400 ms for a redraw.
   - S template wall at (13, -6); upward move from start stops at y = -5. Pick open tiles.
   - Template count is 7 (S plus A to F).
   - Overload: countdown runs before the eat; after one eat `ticksLeft` is 360. Step until overload triggers.
   - Freeze the glitch (`freezeGlitch`) in tests not about it; a 600-tick test died to it (M15).
   - Spark moves ~0.125 tiles/tick; reaching a target takes ~24 ticks (a 20-tick limit failed, 60 passed).
   - A lancer that stops at a wall and re-sights from the far side charges back. Correct; test the stop directly.
   - Event windows (M17): filter events strictly after the previous event's tick; `>= t0` caught the prior test's `chainBroken`.
   - Chain breaks (M17): walking past a core into empty tiles breaks the chain legitimately. Step one tick at a time to confirm. Pickups are not in the sim until M18.
5. **Classic reset after endless (M13).** Only `highScore` (7.11) may differ from a fresh classic state; endless HUD items must hide (M16).
6. **Glitch destroys drones (M15).** A drone the glitch reaches is removed.
7. **Leftover stubs (M15, M17).** Unused `var`s, self-assignments, `0 * x` terms and scratch flags survived edits. Re-read each edited block and keep only the spec rule.
