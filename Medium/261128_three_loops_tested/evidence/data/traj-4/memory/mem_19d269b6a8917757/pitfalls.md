# Pitfalls that failed the verifier or wasted attempts

- **Renderers read `sim.s`, not the snapshot (M18).** A field drawn by render.js or view3d.js must be on `s.endless`,
  set in `refreshDerived`. In `getState()` only, it draws nothing. M18 caught this by tracing the code path.
- **Missing names fail whole criteria.** M13: `S.debug.clearDrones is not a function`. M16: `setChain` missing although
  its HUD worked. Grep the spec for every `debug.` / `SparkRun.` name and check exact spelling.
- **Spec effects can be missing even when state is right.** M17: no `Overflow` announcement (AC-17.5). For each AC
  naming an announcement or HUD change, trace the code that fires it.
- **Freeze flags stop the whole drone AI.** M15: a sleeper on Spark's tile woke under `freezeDrones` and killed him.
  Run wake/move only when `!s.flags.freezeDrones`. Collisions still run; targets are still computed.
- **Shared end handlers double-fire effects (M18).** The bomb branch called `bombExplode` and `endPower`, which also
  exploded. When adding a branch effect, check the shared end handler.
- **Self-checks can pass while the verifier fails.** Cover every flag in the hook table, combined cases included.
- **Harness mistakes look like code bugs.** M16: 14/20 failed, all harness. Call `setCameraMode` before `reset`;
  `step(1)` after `setPlayer`. Put test drones on open tiles in sight range.
- **Harness mistakes, M18.** A soak died at tick 255 with the glitch unfrozen. A beam-into-wall test used an open
  corridor. A stealth test read the hunter before it moved. A zap score included an eaten bit. A check expected three
  pickups, but chunks S, A, B hold two.
- **Exact-tick soak counters.** `ticksLeft === 359` may never occur under random input. Count events instead.
- **Pick test tiles from the real map.** M17: `pair: null` because template S has no free neighbours near the start.
  Print template rows and generate enough chunks first. Use fresh pickups per section; eaten ones leave empty tiles.
- **Render exceptions are failures.** `view3d.js` looped over 29 fixed rows of an empty endless array and threw.
  Iterate over tiles that exist; render endless with drones and pickups in 2D and 3D.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic.
- **Undefined constants.** M15 used `EDRONE_SPEED_FRIGHT`, which did not exist. Run `node --check` and grep new names.
- **Glitch setup.** A glitch north of Spark (-13.6 vs -2) kills on contact; place it just south (-1.9), keep
  `glitchY - y >= 0.5`, use `freezeGlitch` for drone tests, and re-place Spark about every 100 ticks.
- **Template geometry.** Each endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** `death` with `{cause:'glitch', lives:0}`, then the 90-tick `dying` path.
