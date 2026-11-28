# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook fails whole criteria.** M13 a01 (120/123): `S.debug.clearDrones is not a function` in AC-13.4-6.
  M16 a01 (141/142): `S.debug.setChain is not a function` in AC-16.6, even though its HUD code worked. Before the
  self-check, grep the spec for every `debug.` / `SparkRun.` name and confirm each exists with the exact spelling.
- **Freeze flags stop the whole drone AI, not only movement.** M15 a01 (135/136): a sleeper on Spark's tile woke
  under `freezeDrones` and killed him. Fix: run the wake/move loop in `endlessTick` only when `!s.flags.freezeDrones`.
  Collisions still run (a frozen active drone can kill; a frozen asleep drone is harmless). Targets are still computed.
- **Self-checks can pass while the verifier fails.** M15 a01's 23/23 missed the frozen-sleeper case; M16 a01's
  HUD checks missed the absent hook. Cover every flag in the hook table, combined cases included, and every hook name.
- **Harness mistakes look like code bugs** (M16 a01: 14/20 failed, all harness). Call `setCameraMode` before `reset`
  (after it, no snap happens). After `setPlayer`, `step(1)` at least, because the camera glides at k=0.12 per tick.
  Put test drones on open tiles inside their sight range.
- **Render exceptions are failures.** `view3d.js` looped over a fixed 29 rows of an empty tile array in endless and
  threw. Iterate over the tiles that exist. Render in the new mode, with drones present, in both 2D and 3D, and check page errors.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic. `clearDrones` only acts in endless.
- **Undefined constants.** M15 a01 used `EDRONE_SPEED_FRIGHT`, which did not exist. Run `node --check` and grep new names.
- **Test-setup mistakes that look like code bugs:**
  - A glitch north of Spark (-13.6 vs -2) kills on contact. Place it just south (M14 used -1.9), keep `glitchY - y >= 0.5`.
  - The glitch can kill Spark around tick 240 in long runs. Use `freezeGlitch` when testing drones.
  - A glitch can pass Spark during `step(100)` when a wall blocks him. Re-place Spark about every 100 ticks.
  - A lancer 14 tiles away stays idle (sight range 12). A wall in template S stopped Spark one tile early.
- **Template geometry.** Every endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** It uses `death` with `{cause:'glitch', lives:0}` and the 90-tick
  `dying` then `gameOver` path.
