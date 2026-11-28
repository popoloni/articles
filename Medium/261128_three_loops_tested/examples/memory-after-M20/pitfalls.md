# Pitfalls that failed the verifier or wasted attempts

- **Renderers read `sim.s`, not the snapshot (M18).** A drawn field must be on `s.endless`, set in `refreshDerived`.
- **Missing or misnamed names fail whole criteria.** M13: `S.debug.clearDrones is not a function`. M16: `setChain` missing.
  M20: `SparkRun.setFlags` does not exist; it is `SparkRun.debug.setFlags`. M15: undefined `EDRONE_SPEED_FRIGHT`.
  Grep every `debug.` / `SparkRun.` name and constant; run `node --check`.
- **Spec effects can be missing even when state is right.** M17: no `Overflow` announcement (AC-17.5). Trace the code
  that fires each announcement or HUD change named in an AC.
- **Freeze flags stop the whole drone AI.** M15: a sleeper woke under `freezeDrones` and killed Spark. Run wake/move
  only when `!s.flags.freezeDrones`. Collisions still run; targets are still computed.
- **Shared end handlers double-fire effects (M18).** The bomb branch called `bombExplode` and `endPower`, which also
  exploded. Check the shared end handler when adding a branch effect.
- **Self-checks can pass while the verifier fails.** Cover every hook-table flag, combined cases included.
- **Zero-count checks pass silently.** M20: the 2D render check reported `renders: 0, draws: 0` with no errors, so the
  2D path was never exercised. Assert counts are above 0.
- **Render exceptions are failures, and the page loop hides them.** `view3d.js` threw on an empty endless array (29 fixed
  rows). The rAF loop swallows errors, so wrap the render `catch` blocks in a scratch copy, or call the renderer directly.
  Render endless with drones and pickups in 2D and 3D. Never edit the workspace for this.
- **Harness mistakes look like code bugs.** M16: 14/20 failed, all harness. Call `setCameraMode` before `reset`;
  `step(1)` after `setPlayer`. Put test drones on open tiles in sight range. M18: a soak died with the glitch unfrozen.
  M20: `tileAt` threw on fractional coordinates (use `tileX`/`tileY`).
- **Comparing against a fresh page.** `highScore` rises from endless scores (spec 7.11); exclude it from classic comparisons.
- **Exact-tick counters.** `ticksLeft === 359` may never occur under random input. Count events instead.
- **Pick test tiles from the real map.** M17: `pair: null` because template S has no free neighbours near the start.
  Print template rows and generate enough chunks first. Use fresh pickups per section.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic.
- **Glitch setup.** A glitch north of Spark (-13.6 vs -2) kills on contact; place it just south (-1.9), keep
  `glitchY - y >= 0.5`, use `freezeGlitch` for drone tests and soaks, and re-place Spark about every 100 ticks.
- **Template geometry.** Each endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** `death` with `{cause:'glitch', lives:0}`, then the 90-tick `dying` path.
