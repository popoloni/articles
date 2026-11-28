# Pitfalls that failed the verifier or cost turns

- **Missing debug hook (M13, M16; the only two failed attempts on record):** M13 failed on `S.debug.clearDrones is not a function`; M16 on `S.debug.setChain`. The verifier calls `SparkRun.debug.<name>`. Before finishing, collect every `debug.` name the ACs and the spec's hook table use, and confirm each exists on `sim.debug`.
- **Missing mechanic (M14):** the glitch had no code. Grep the milestone keywords (`glitch`, `drone`, `chain`, `power`); implement if absent.
- **Wrong names (M15):** `S.endlessTileAt` does not exist; the field is `overflows`, not `overloads`. Grep exact text before editing.
- **Harness load order (M20):** loading `sim.js` before `endless-data.js` threw `reading 'TEMPLATES'`. Load data first.
- **Harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args; use `S.debug.*`, not `S.*`.
- **Pixel probes off-canvas (M16):** `[0,0,0]` meant outside the canvas. Confirm the point is on canvas, or scan for the expected colour.
- **Chasers at fixed rows miss (M14):** Spark moves about 7.5 tiles per 60 ticks. Read Spark's position after stepping, then place the chaser behind it.
- **Hand-traced drone paths (M15):** a wrong assertion, not a bug. Derive moves from the decision rule at each tile centre.
- **Test at the tick the rule fires:** a wall is hit one tick after Spark reaches a tile centre.
- **Count events per game (M20):** a `powerup` count summed over nine games looked inflated. Count per game, and never count the same event from two lists.
- **Unexplained pickup check (M20):** a "pickups no longer `P`" check read 0 while power-ups were active. Unresolved; check tile contents directly when touching pickups.
- **Random input dies fast (M20):** a random walk hit glitch contact at tick 256 despite `invulnerable`. Restart on `gameOver` and bias input north for long soaks.
- **Timing in a dead game (M20):** `step(3600)` after game over proves little. Time in a live endless game.
- **Classic-after-endless diffs:** `highScore` differs legitimately; exclude only that field.
- **Whole-file rewrites (M16 attempt 1):** rewriting `render.js` and `view3d.js` widened the blast radius for a one-hook failure. Prefer targeted Edits.
- **Do not hard-code map sizes or assume chunk removal.** Chunks are only added.
