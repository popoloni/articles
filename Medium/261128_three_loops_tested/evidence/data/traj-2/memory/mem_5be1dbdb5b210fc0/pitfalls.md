# Pitfalls that cost verifier points (M13 to M19)

1. **Missing debug hook (M13; M16 att 1).** `clearDrones` and `setChain` were not on `sim.debug`; AC-16.6 failed 141/142 though own checks passed. Grep every hook name the ACs use.
2. **Report the named quantity (M14).** `glitchSpeed` is the effective rate (18 at cap), not base 6.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on empty tiles. Return early when `gameMode === 'endless'`.
4. **Wrong test expectations (M13 to M19).** Derive numbers from code and spec first:
   - Spark moves before the glitch step; use its post-move `y`. A glitch more than 0.5 away does not kill on the next tick.
   - Pixel tests: a glitch front north of Spark covers Spark's pixel; put it south and wait ~400 ms.
   - S template wall at (13, -6); an upward move from the start stops at y = -5 (M19 hit this too). Template count is 7.
   - Spark moves ~0.125 tiles/tick; reaching a target takes ~24 ticks.
   - The glitch advances north, so "advancing" means `glitchY` decreases (M19).
   - Event windows: filter events strictly after the previous tick (`>= t0` caught old events, M17).
   - Chain breaks by walking into empty tiles are legitimate; step tick by tick.
5. **Classic reset after endless (M13).** Only `highScore` may carry over; endless HUD must hide (M16). Endless best distance (`bestDistance`) is a separate game-wide value (M19).
6. **Leftover stubs (M15, M17, M18).** Unused `var`s, self-assignments and scratch flags survive edits. Re-read edited blocks.
7. **Duplicate view work (M18).** Pickups were already drawn from `s.endless.pickups`; the sim data was missing.
8. **Frozen-drone tests hide bugs (M18).** Pass with drones frozen, then soak unfrozen for 600 ticks.
9. **Persisted values need validation (M19).** Stored best distance must be a plain non-negative integer; `abc`, `-5` and `1.5` are ignored on load.
