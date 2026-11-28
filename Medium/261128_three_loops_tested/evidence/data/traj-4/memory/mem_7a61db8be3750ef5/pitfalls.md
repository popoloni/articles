# Pitfalls that failed the verifier or self-tests

- **Missing debug hooks (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `S.debug.X is not a function`. Grep the verdict's `debug.*` names first. Check from file://: `typeof SparkRun.debug[name] === 'function'`.
- **`givePower` exists since M18.** `setFlags({freezeDrones:true})` freezes drones for power tests.
- **Report effective speed (M14, AC-14.2).** During catch-up (×3), `glitchSpeed` must be `v × mult`. Reporting base 6 scored 128/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5`, `die('glitch')` fires. `setGlitch(-100)` kills Spark on the same tick. Place the glitch from `getState()` or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows the glitch passed must not return when `setGlitch` moves the front backward.
- **Intended edges are not bugs.** Spark stops at y = -5 in endless, so a wall at (13, -6) is correct. In real-time tests, check "moved north" as distance ≥ 2 from the start (M19).
- **Tile bounds.** `tileAt` returns null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11).
- **Drones (M15).** Use the id returned by `spawnDrone` or read `getState().drones`; assert on specific ids, not counts. Compute waits as distance ÷ speed.
- **Pixel samples must project on-canvas (M16).** An off-canvas wall reads background.
- **Overflow needs its own announcer path (M17).** Check the on-screen text "Overflow", not only `bestChain`.
- **rAF swallows draw errors (M16).** Call the 2D and 3D draw functions directly in a soak.
- **Classic has `endless: null` (M16).** Guard reads of `st.endless.*`.
- **Walkable test positions (M18).** Check `tileAt` before placing Spark or a drone. Row -10, column 13 is a wall.
- **Check harness expectations against the sim (M18).** Confirm with `getState()` first.
- **Death tests (M19).** Step out of `ready` (120 ticks) before killing Spark. Classic starts with 3 lives, so use `lives: 1` for a one-kill test.
- **Overlay text regex (M19).** Digits run into letters (`3SCORE`), so `\b` fails. Use `(?!\d)`.
- **Browser closures (M19).** Pass Node variables into `page.evaluate` as arguments.
