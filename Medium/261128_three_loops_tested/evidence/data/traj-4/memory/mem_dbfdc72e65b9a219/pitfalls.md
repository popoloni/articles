# Pitfalls that failed the verifier or wasted attempts

Recurring causes: missing names (M13, M16), spec-mandated effects never fired (M17), harness setup (M14, M16).

- **Missing debug hook fails whole criteria.** M13 a01: `S.debug.clearDrones is not a function`. M16 a01: `setChain`
  missing although its HUD worked. Grep the spec for every `debug.` / `SparkRun.` name and confirm exact spelling.
- **Spec-mandated effects can be missing even when state is right.** M17 a01: no `Overflow` announcement was made
  (AC-17.5). Fixed with `onAnnounce` in sim.js, routed by main.js. For each AC naming an announcement or HUD change,
  trace the code that fires it.
- **Freeze flags stop the whole drone AI.** M15 a01: a sleeper on Spark's tile woke under `freezeDrones` and killed him.
  Run the wake/move loop only when `!s.flags.freezeDrones`. Collisions still run; targets are still computed.
- **Self-checks can pass while the verifier fails.** Cover every flag in the hook table, combined cases included, and every hook name.
- **Harness mistakes look like code bugs.** M16 a01: 14/20 failed, all harness. Call `setCameraMode` before `reset`.
  After `setPlayer`, `step(1)` at least (camera glides at k=0.12). Put test drones on open tiles inside sight range.
- **Pick test tiles from the real map.** M17 a01: `pair: null` because template S has no adjacent space tiles near the
  start. Print the template rows first.
- **Test pickups get consumed.** M17 a01: a bit eaten earlier in the script left an empty tile. Use fresh targets per section.
- **Render exceptions are failures.** `view3d.js` looped over a fixed 29 rows of an empty array in endless and threw.
  Iterate over tiles that exist. Render endless with drones in 2D and 3D, and check page errors.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic.
- **Undefined constants.** M15 a01 used `EDRONE_SPEED_FRIGHT`, which did not exist. Run `node --check` and grep new names.
- **Glitch test setup.** A glitch north of Spark (-13.6 vs -2) kills on contact; place it just south (M14: -1.9), keep
  `glitchY - y >= 0.5`. It can kill around tick 240 in long runs, so use `freezeGlitch` when testing drones. Re-place
  Spark about every 100 ticks. A lancer 14 tiles away stays idle (sight 12).
- **Template geometry.** Each endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** It uses `death` with `{cause:'glitch', lives:0}`, then the 90-tick `dying` and `gameOver` path.
