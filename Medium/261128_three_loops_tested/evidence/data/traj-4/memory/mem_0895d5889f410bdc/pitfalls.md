# Pitfalls that failed the verifier or self-tests

- **Missing debug hook crashes criteria.** M13 attempt 1 passed 120/123; AC-13.4/13.5/13.6 crashed with `S.debug.clearDrones is not a function`. Add the function to `sim.debug`. main.js wraps every debug key, so a missing name becomes a crash, not a soft fail.
- **Grep the verifier's names before coding.** Search for each `debug.*` name in the verdict. M13 attempt 2 found endless mode already present, needed only the missing hook, and passed 123/123.
- **Check hook exposure after adding hooks.** In the M15 page check, `SparkRun.debug.setChain` and `givePower` were `undefined`. Confirm any name a criterion calls exists in `sim.debug`.
- **Reported speed must equal effective speed (M14, AC-14.2).** Attempt 1 scored 128/129: during catch-up (×3) it reported base 6, but the verifier expected 18. Fix: compute the catch-up multiplier before moving the glitch, then set `glitchSpeed = v × mult`. Passed 129/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5` the sim calls `die('glitch')`. Calls such as `setGlitch(-100)`, `(-1)` or `(-500)` kill Spark on the same tick. Read Spark's position with `getState()` and place the glitch where the test needs it, or use `freezeGlitch`. In M15 a glitch 2 tiles behind Spark did not kill; the kill case passed only at -9.8 relative to Spark.
- **Discarded rows stay dead (M14).** Rows discarded by the glitch must not return when `setGlitch` moves the front backward.
- **Do not "fix" intended edges.** Spark stops at y = -5 in endless. A wall at (13, -6) is correct.
- **Endless tile bounds.** `tileAt` must return null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression after endless.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11). Not a bug.
- **Moving Spark generates chunks and drones (M15).** `setPlayer` near the top can trigger chunk generation (while `topRow > player.y - 40`), which spawns new drones. Tests that assert "no drones" or fixed counts fail. Assert on specific ids (`!drones.some(d => d.id === hid)`).
- **Do not hard-code drone ids (M15).** Ids come from spawn order. After `clearDrones` the first id is not necessarily 1. Use the id returned by `spawnDrone` or read `getState().drones`.
- **Drone chain score includes the core bonus (M15).** The first caught drone scored 200, not 150: the core's +50 adds to the chain value (150, 300, 600, 1200). Include it in score expectations.
- **Wait long enough for slow drones (M15).** A lancer needs about 100 ticks to reach a wall; a 60-tick wait failed. Compute waits from distance ÷ speed.
