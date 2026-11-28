# Pitfalls that failed the verifier or self-tests

- **Missing debug hooks (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `S.debug.X is not a function`. Grep the verdict's `debug.*` names before coding and fix every one reported `undefined`. Final check from file://: `typeof SparkRun.debug[name] === 'function'`.
- **`givePower` exists since M18.** `setFlags({freezeDrones:true})` freezes drones for power tests.
- **Report effective speed (M14, AC-14.2).** During catch-up (×3), `glitchSpeed` must be `v × mult`. Reporting base 6 scored 128/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5`, `die('glitch')` fires. `setGlitch(-100)`, `(-1)` or `(-500)` kill Spark on the same tick. Place the glitch from `getState()` or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows the glitch passed must not return when `setGlitch` moves the front backward.
- **Intended edges are not bugs.** Spark stops at y = -5 in endless, so a wall at (13, -6) is correct.
- **Tile bounds.** `tileAt` returns null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11).
- **Drones (M15).** Moving Spark near the top spawns chunks and drones. Use the id returned by `spawnDrone` or read `getState().drones`; assert on specific ids, not counts. A lancer needs about 100 ticks to reach a wall, so compute waits as distance ÷ speed.
- **Pixel samples must project on-canvas (M16).** An off-canvas wall reads background.
- **Chain counting (M17).** `chainBroken.length` = chain before the space + 1, because the bit on the tile before the space counts. Bit value uses the chain after incrementing (chain 128 → 20, chain 192 → 30).
- **Overflow needs its own announcer path (M17).** Check the on-screen text "Overflow", not only `bestChain`.
- **rAF swallows draw errors (M16).** Call the 2D and 3D draw functions directly in a soak.
- **Classic has `endless: null` (M16).** Guard reads of `st.endless.*`.
- **Test positions must be walkable (M18).** Check `tileAt` before placing Spark or a drone. Row -10, column 13 is a wall.
- **Check harness expectations against the sim (M18).** Two M18 failures were a wrong pause value and a wrong hunter direction map. Confirm with `getState()` first.
