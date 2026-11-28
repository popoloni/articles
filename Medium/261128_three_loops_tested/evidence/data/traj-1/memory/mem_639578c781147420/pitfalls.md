# Pitfalls that failed the verifier or cost turns

- **Missing debug hook, recurring (M13 120/123; M16 141/142):** M13 failed on `S.debug.clearDrones is not a function`; M16 failed AC-16.6 on `S.debug.setChain is not a function`, even though the mechanic and rendering were otherwise complete. The verifier calls `SparkRun.debug.<name>`. Before finishing, collect every `debug.` name the milestone's ACs use (and the debug-hook table in the spec), and confirm each exists on `sim.debug`. These two gaps are the only failures in seven attempts so far.
- **Missing mechanic (M14):** the glitch had no code, though chunks, tile lookup and overload existed. Grep the milestone's keyword (`glitch`, `drone`, `chain`, `overflow`) first; implement if absent.
- **Side effect with no consumer (M17):** overflow needed an announcement, but the announcer was only driven by `onPhase` and main.js did not read sim events. Check that a new event or message has a consumer; if not, add a hook (`onAnnounce`) in `SparkSim.create` in main.js.
- **Wrong names in edits and tests (M15):** `S.endlessTileAt` does not exist (use `SparkRun.endless.tileAt`); an Edit on `overloads:` failed because the field is `overflows`. Grep exact text before editing.
- **Harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args; use `S.debug.*`, not `S.*`.
- **Pixel probes can sample off-canvas (M16):** a probe read `[0,0,0]`, which meant the point was outside the canvas, not that the colour was missing. Confirm the sample point is on canvas, or scan for the expected colour (`#ef4444` found 37,240 pixels this way).
- **Chasers placed at fixed rows miss:** Spark moves about 7.5 tiles per 60 ticks. Read Spark's position after stepping, then place the chaser behind it (M14).
- **Do not assert hand-traced drone paths (M15):** a faller's turn and drop through a gap was the spec rule working; the assertion was wrong. Derive moves from the decision rule at each tile centre.
- **Test at the tick the rule fires:** e.g. a wall is hit one tick after Spark reaches a tile centre.
- **Do not assert state long after an event (M17):** after a chain break Spark keeps moving and eating for ticks, so `chain === 0` 30 ticks later failed. Assert the event's fields at the tick it fires.
- **Count events once:** the same bit event can appear in two lists.
- **Do not hard-code map sizes or assume chunk removal.** Chunks are only added.
- **Whole-file rewrites widen the blast radius (M16 attempt 1):** it rewrote `render.js` and `view3d.js` in full. The failure was only a hook, so prefer targeted Edits for small gaps.
