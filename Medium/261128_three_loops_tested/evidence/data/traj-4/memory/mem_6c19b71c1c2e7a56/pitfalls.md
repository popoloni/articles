# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook = whole criteria fail.** M13 attempt 01 passed 120/123. AC-13.4, 13.5 and 13.6 crashed
  with `S.debug.clearDrones is not a function`. Any hook named in the spec or used by the verifier must exist
  on `sim.debug` with the exact name. Grep the spec for `debug.` names and check each one exists before finishing.
- **Uncaught render exceptions are failures.** In endless mode `view3d.js` looped over a fixed 29 rows of an
  empty tile array and threw. Renderers must iterate over the tiles that exist, not hard-coded classic sizes.
  Run a render pass in the new mode and check for page errors.
- **Classic regressions when touching shared code.** Debug or helper changes must be no-ops in classic mode.
  Example: `clearDrones` empties drones only in endless mode, because classic code assumes four drones.
- **Test-expectation mistakes look like code bugs.** Attempt 01 and 02 each had a failing self-check that was
  the harness's fault: a wall at (13,-6) in template S stopped Spark at (13,-5), and the scatter-to-chase switch
  lands on the 360th playing tick (AC-3.8 allows +-1). Before changing code, check the expectation against
  the maze and the spec's tolerance.
- **Template geometry.** All endless templates must be exactly 27 columns by 16 rows with wall borders, so Spark
  cannot tunnel sideways out of the maze. Validate with a quick check script after editing `endless.js`.
