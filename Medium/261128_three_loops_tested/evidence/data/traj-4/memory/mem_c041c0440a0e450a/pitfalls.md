# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook = whole criteria fail.** M13 attempt 01 passed 120/123. AC-13.4, 13.5 and 13.6 crashed
  with `S.debug.clearDrones is not a function`. Any hook named in the spec or used by the verifier must exist
  on `sim.debug` with the exact name (`setGlitch`, `freezeGlitch`, `clearDrones`, ...). Grep the spec for `debug.`
  names and check each one exists before finishing.
- **Uncaught render exceptions are failures.** In endless mode `view3d.js` looped over a fixed 29 rows of an
  empty tile array and threw. Renderers must iterate over the tiles that exist, not hard-coded classic sizes.
  Run a render pass in the new mode and check for page errors.
- **Classic regressions when touching shared code.** Debug or helper changes must be no-ops in classic mode.
  Example: `clearDrones` empties drones only in endless mode, because classic code assumes four drones.
- **Test-expectation mistakes look like code bugs.** Several self-checks failed because of the harness, not the game:
  - A wall in template S stopped Spark one tile early (expected position was wrong). Check the maze first.
  - The scatter-to-chase switch lands on the 360th playing tick; AC-3.8 allows +-1.
  - Speed steps: `playTicks` counts ticks *before* the current one, so the first 2.25 speed appears on the
    601st playing tick, not the 600th.
  - Placing the glitch north of Spark (e.g. `setGlitch(-300)`) kills Spark at once and triggers catch-up.
    Use `freezeGlitch` and place the glitch a little south of Spark (M14 used -1.9 with a margin).
  - A glitch can pass Spark during a long `step(100)` when a wall blocks him. Re-place Spark every ~100 ticks.
  Before changing code, check the expectation against the maze and the spec's tolerance.
- **Template geometry.** All endless templates must be exactly 27 columns by 16 rows with wall borders, so Spark
  cannot tunnel sideways out of the maze. Validate with a quick check script after editing `endless.js`.
- **Glitch kill must bypass invulnerability.** The glitch contact kill ignores `invulnerable`. Death for the
  glitch uses `death` with `{cause:'glitch', lives:0}` and reuses the 90-tick `dying` then `gameOver` path.
