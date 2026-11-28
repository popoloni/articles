# Pitfalls that failed the verifier or cost turns

- **Missing debug hook (M13, 120/123):** `S.debug.clearDrones is not a function`. The verifier calls `SparkRun.debug.<name>`; every name it uses must exist on `sim.debug` (no events, no score for `clearDrones`). Grep the spec for every `debug.` name before finishing.
- **Missing mechanic (M14):** the glitch had no code, though chunks, tile lookup and overload existed. Grep the milestone's keyword (`glitch`, `drone`) first; implement if absent.
- **Wrong names in edits and tests (M15):** `S.endlessTileAt` does not exist (use `SparkRun.endless.tileAt`); an Edit on `overloads:` failed because the field is `overflows`. Grep exact text before editing.
- **Harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args; use `S.debug.*`, not `S.*`.
- **Chasers placed at fixed rows miss:** Spark moves about 7.5 tiles per 60 ticks. Read Spark's position after stepping, then place the chaser behind it (M14).
- **Do not assert hand-traced drone paths (M15):** a faller's turn and drop through a gap was the spec rule working; the assertion was wrong. Derive moves from the decision rule at each tile centre.
- **Test at the tick the rule fires:** e.g. a wall is hit one tick after Spark reaches a tile centre.
- **Count events once:** the same bit event can appear in two lists.
- **Do not hard-code map sizes or assume chunk removal.** Chunks are only added.
