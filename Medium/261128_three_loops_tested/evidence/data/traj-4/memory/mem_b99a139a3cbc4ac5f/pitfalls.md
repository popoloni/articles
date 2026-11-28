# Pitfalls that failed the verifier or self-tests

- **Missing debug hook (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `S.debug.X is not a function`, failing the criterion. M13: `clearDrones`. M16 attempt 1 failed only on `setChain` (141/142). The M15 page check had already shown `setChain` and `givePower` as `undefined`, and nobody fixed them then.
- **Fix every hook a check reports as `undefined`, not only the one a criterion names.**
- **Grep the verdict's `debug.*` names before coding.** M13 attempt 2 found endless mode already present, needed only the missing hook, and passed 123/123.
- **Final hook check:** from a file:// load, confirm `typeof SparkRun.debug[name] === 'function'` for every hook the criteria use.
- **Report effective speed (M14, AC-14.2).** During catch-up (×3), `glitchSpeed` must be `v × mult`. Reporting base 6 scored 128/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5`, `die('glitch')` fires. `setGlitch(-100)`, `(-1)` or `(-500)` kill Spark on the same tick. Place the glitch from `getState()` or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows the glitch passed must not return when `setGlitch` moves the front backward.
- **Intended edges are not bugs.** Spark stops at y = -5 in endless, so a wall at (13, -6) is correct.
- **Tile bounds.** `tileAt` returns null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11).
- **Moving Spark spawns drones (M15).** `setPlayer` near the top generates chunks and drones. Assert on specific ids (`!drones.some(d => d.id === hid)`), not on counts.
- **No hard-coded drone ids (M15).** Use the id returned by `spawnDrone`, or read `getState().drones`.
- **Wait for slow drones (M15).** A lancer needs about 100 ticks to reach a wall. Compute waits as distance ÷ speed.
- **Pixel samples must project on-canvas (M16 harness).** An off-canvas wall reads background.
- **Spaces are rare (M16 harness).** About 1 in 1,260 generated tiles is a space. Pick any non-wall live tile as "open".
- **rAF swallows draw errors (M16).** Call the 2D and 3D draw functions directly in a soak to surface exceptions.
- **Classic has `endless: null` (M16 harness).** Guard reads of `st.endless.*`.
