# Pitfalls that failed the verifier or cost turns

- **Missing debug hook (M13, attempt 1, 120/123):** AC-13.4, 13.5, 13.6 crashed with `S.debug.clearDrones is not a function`. The verifier calls `SparkRun.debug.<name>`; every name it uses must exist on `sim.debug`. Fix: add `clearDrones()` to `sim.debug` (no events, no score). Attempt 2 did this in one edit and passed 123/123.
- **Before finishing, grep the spec for every `debug.` name and check it exists** in `sim.js`. Partial endless code from earlier work may already be present; check what exists before writing new code.
- **Milestone mechanics can be entirely absent even when neighbouring endless code exists.** In M14 the glitch had no code at all (chunks, tile lookup and overload existed). Grep for the milestone's own keyword (`glitch`) first; if it is missing, implement it rather than assuming it is there.
- **Test harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args. Also check that helper calls use `S.debug.*` not `S.*`.
- **Position chasers relative to Spark at test time.** Stepping 60 ticks moves Spark about 7.5 tiles, so a chaser placed at a fixed row afterwards was out of reach and the kill check failed (M14 attempt 1). Read Spark's position after stepping, then place the chaser just behind it.
- **Do not hard-code map sizes** from memory: the classic maze is 29 rows, not 31.
- **Wrong test timing:** the wall is hit one tick after Spark reaches a tile centre (e.g. reached at tick 24 -> wall hit at tick 25). Test at the tick the rule fires.
- **Overlapping event lists double-count:** the same bit event can appear in two lists. Count each event once and check values (e.g. bit points 10, chains 1, 2, 3).
- **Chain break:** after a break, chain resets to the broken length; later bits can rebuild it. Assert the broken length, then assert the rebuilt chain.
- **Do not assume chunks are dropped** when Spark moves south; the spec only generates chunks.
- **Far-north generation can be blocked** by the wall at row -6. To test generation far north, place Spark directly there in the harness.
