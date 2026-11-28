# Pitfalls that failed the verifier or self-tests

- **Missing debug hooks (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `not a function`. Check `typeof SparkRun.debug[name]` first. `givePower` exists since M18; `setFlags({freezeDrones:true})` freezes drones for power tests.
- **Effective speed (M14, AC-14.2).** During ×3 catch-up, `glitchSpeed` must be `v × mult`. Reporting base 6 scored 128/129.
- **Glitch kills on contact, even when invulnerable.** `glitchY - player.y < 0.5` fires `die('glitch')`. Place the glitch from `getState()` or use `freezeGlitch`. Random soaks died at tick 436 (M20): freeze it or bias input north.
- **Discarded rows stay dead (M14).** Rows the glitch passed must not return when `setGlitch` moves the front back.
- **Test new invariants on known states (M20).** The first discarded-row check was inverted. Run it on a passing and a failing state first.
- **Soaks may miss overflow (M20).** The 20,000-tick soak had zero overflows. Suggested, unverified: `setChain(255)`, then check the on-screen text.
- **Walkable positions.** `tileAt` is null for `y > 0`, x outside 0–26, and ungenerated rows. Spark stops at y = -5, so a wall at (13, -6) is correct. Row -10, column 13 is a wall (M18). Check `tileAt` before placing Spark or drones.
- **Classic regression.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11). Classic has `endless: null`; guard `st.endless.*` reads (M16).
- **Drones (M15).** Use the id from `spawnDrone` or `getState().drones`; assert on ids, not counts. Waits = distance ÷ speed.
- **Pixels and overflow text.** Pixel samples must project on-canvas (M16). Check on-screen "Overflow", not only `bestChain` (M17).
- **Drawing errors.** rAF swallows them (M16); call 2D and 3D draws directly in a soak.
- **Test setup (M18–M19).** Confirm with `getState()` first. Step out of `ready` (120 ticks) before killing Spark. Classic has 3 lives; use `lives: 1` for one-kill tests. For "moved north", check distance ≥ 2.
- **Harness regexes and closures (M19).** Digits run into letters (`3SCORE`), so use `(?!\d)`, not `\b`. Pass Node variables into `page.evaluate` as arguments.
