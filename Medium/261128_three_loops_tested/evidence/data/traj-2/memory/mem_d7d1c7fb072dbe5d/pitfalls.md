# Pitfalls that cost verifier points (M13 to M20)

1. **Missing debug hook (M13; M16 att 1).** `clearDrones` and `setChain` were not on `sim.debug`; AC-16.6 failed 141/142 though own checks passed. Grep every hook name the ACs use.
2. **Report the named quantity (M14).** `glitchSpeed` is the effective rate (18 at cap), not base 6.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on empty tiles. Return early when `gameMode === 'endless'`.
4. **Wrong test expectations (M13 to M19).** Derive numbers from code and spec first:
   - Spark moves before the glitch step; use its post-move `y`.
   - A glitch front north of Spark covers its pixel; put it south and wait ~400 ms.
   - S template wall at (13, -6); an upward move from the start stops at y = -5.
   - Spark moves ~0.125 tiles/tick; reaching a target takes ~24 ticks.
   - Event windows: filter events strictly after the previous tick (`>= t0` caught old events, M17).
   - Chain breaks by walking into empty tiles are legitimate; step tick by tick.
5. **Classic reset after endless (M13).** Only `highScore` carries over; endless HUD must hide (M16). `bestDistance` is a separate game-wide value (M19).
6. **Leftovers and duplicate work (M15, M17, M18).** Unused `var`s and scratch flags survive edits; re-read edited blocks. Pickups were already drawn from `s.endless.pickups` (M18).
7. **Frozen-drone tests hide bugs (M18).** Pass with drones frozen, then soak unfrozen for 600 ticks.
8. **Persisted values need validation (M19).** Stored best distance must be a plain non-negative integer; `abc`, `-5`, `1.5` are ignored on load.
9. **Same-page determinism false alarm (M20).** `bestDistance` and `highScore` carry over within one page (localStorage). Compare determinism across two fresh pages.
10. **Probes must step until the event (M20).** Spark needs ~8 ticks to reach a nearby bit; a one-step probe looks like a failure. Loop with a tick cap.
11. **Harness API arity (M20).** Playwright `page.evaluate` takes one argument; pass `{ seed, ticks }` as one object.
