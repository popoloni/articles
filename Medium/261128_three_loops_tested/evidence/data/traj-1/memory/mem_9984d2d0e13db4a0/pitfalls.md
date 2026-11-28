# Pitfalls that failed the verifier or cost turns

- **Missing debug hook, recurring (M13 120/123; M16 141/142):** M13 failed on `S.debug.clearDrones is not a function`; M16 failed AC-16.6 on `S.debug.setChain is not a function`, even though the mechanic and rendering were otherwise complete. The verifier calls `SparkRun.debug.<name>`. Before finishing, collect every `debug.` name the milestone's ACs use (and the debug-hook table in the spec), and confirm each exists on `sim.debug`. M18 added `givePower` in the same pass as its mechanic and passed first time.
- **Missing mechanic (M14):** the glitch had no code, though chunks, tile lookup and overload existed. Grep the milestone's keyword (`glitch`, `drone`, `chain`, `pickup`) first; implement if absent.
- **Wrong names in edits and tests (M15):** `S.endlessTileAt` does not exist (use `SparkRun.endless.tileAt`); an Edit on `overloads:` failed because the field is `overflows`. Grep exact text before editing.
- **Harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args; use `S.debug.*`, not `S.*`.
- **Long forced-tick tests die to the glitch (M18):** a 360-tick forced run let the glitch advance and kill Spark, so a bomb-timeout check failed. Set `freezeGlitch` for any long test that is not about the glitch.
- **Pixel probes can sample off-canvas (M16):** a probe read `[0,0,0]`, which meant the point was outside the canvas, not that the colour was missing. Confirm the sample point is on canvas, or scan for the expected colour (`#ef4444` found 37,240 pixels this way).
- **Chasers placed at fixed rows miss:** Spark moves about 7.5 tiles per 60 ticks. Read Spark's position after stepping, then place the chaser behind it (M14).
- **Do not assert hand-traced drone paths (M15):** a faller's turn and drop through a gap was the spec rule working; the assertion was wrong. Derive moves from the decision rule at each tile centre.
- **Use the drone's post-turn `dir` (M18):** a hunter spawned on a tile centre turned on its first tick, so a stealth-target check based on the spawn `dir` was wrong. Compute expected targets from the `dir` after the first step.
- **Test at the tick the rule fires:** e.g. a wall is hit one tick after Spark reaches a tile centre.
- **Count events once:** the same bit event can appear in two lists.
- **Do not hard-code map sizes or assume chunk removal.** Chunks are only added.
- **Whole-file rewrites widen the blast radius (M16 attempt 1):** it rewrote `render.js` and `view3d.js` in full. The failure was only a hook, so prefer targeted Edits for small gaps. M18 used about a dozen targeted Edits on `sim.js` and passed.
