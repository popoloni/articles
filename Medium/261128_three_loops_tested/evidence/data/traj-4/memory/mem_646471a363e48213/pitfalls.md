# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook = whole criteria fail.** M13 attempt 01 passed 120/123: AC-13.4, 13.5 and 13.6 crashed
  with `S.debug.clearDrones is not a function`. Every hook named in the spec or used by the verifier must exist
  on `sim.debug` with the exact name. Grep the spec for `debug.` and `SparkRun.` names and check each one.
- **Freeze flags must stop the whole drone AI, not only movement.** M15 attempt 01 passed 135/136. AC-15.3
  failed: a sleeper on Spark's tile woke during `freezeDrones` and killed him. The wake/move loop in
  `endlessTick` ignored the flag. Fix (attempt 02): run the wake and move loop only when
  `!s.flags.freezeDrones`. Collision checks still run, so a frozen active drone can still kill, and a frozen
  asleep drone stays harmless. Targets are still computed. SPEC section 6 says frozen drones neither move nor
  change state. Self-check: place a drone on Spark's tile with `freezeDrones: true` and step.
- **Self-checks can pass while the verifier fails.** Attempt 01's 23/23 self-check missed the frozen-sleeper
  case. Add a case for every flag in the spec's hook table, including the combined cases.
- **Uncaught render exceptions are failures.** In endless mode `view3d.js` looped over a fixed 29 rows of an
  empty tile array and threw. Renderers must iterate over the tiles that exist. Run a render pass in the new
  mode, including 3D with drones present, and check for page errors.
- **Classic regressions when touching shared code.** Debug or helper changes must be no-ops in classic mode.
  Example: `clearDrones` empties drones only in endless mode, because classic code assumes four drones.
- **Undefined constants.** Attempt 01 referenced `EDRONE_SPEED_FRIGHT`, which did not exist. Use `node --check`
  and grep new constant names before running tests. Literal values are acceptable if they match the spec.
- **Test-setup mistakes look like code bugs.** Check the expectation against the maze and the spec before
  changing code:
  - Glitch placed north of Spark (y -13.6 vs Spark -2) killed Spark on contact. Put the glitch a little south
    of Spark (M14 used -1.9) and keep `glitchY - y >= 0.5`.
  - A glitch can kill Spark around tick 240 during a long run. Use `freezeGlitch` when testing drones.
  - A lancer 14 tiles away stays idle because sight range is 12. Place test lancers within 12 tiles.
  - A wall in template S stopped Spark one tile early. Check the maze first.
  - The scatter-to-chase switch lands on the 360th playing tick. AC-3.8 allows +-1.
  - Speed steps: `playTicks` counts ticks before the current one, so the first 2.25 speed appears on the 601st
    playing tick, not the 600th.
  - A glitch can pass Spark during a long `step(100)` when a wall blocks him. Re-place Spark every ~100 ticks.
- **Template geometry.** Every endless template must be exactly 27 columns by 16 rows with wall borders, so
  Spark cannot tunnel out. Validate with a quick check after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** Death for the glitch uses `death` with `{cause:'glitch', lives:0}`
  and reuses the 90-tick `dying` then `gameOver` path.
