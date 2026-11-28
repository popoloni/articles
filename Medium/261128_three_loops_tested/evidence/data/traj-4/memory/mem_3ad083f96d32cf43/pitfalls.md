# Pitfalls that failed the verifier

- **Missing debug hook crashes criteria.** M13 attempt 1 passed 120/123, but AC-13.4/13.5/13.6 crashed with `S.debug.clearDrones is not a function`. Fix: add the function to `sim.debug`. main.js wraps every debug key, so a verifier-called name missing from sim.debug becomes a crash, not a soft fail.
- **Grep the verifier's names before coding.** Search the workspace for each `debug.*` name the verdict mentions. M13 attempt 2 found endless mode already in place and needed only the missing hook; it passed 123/123.
- **Reported speed must equal the effective speed (M14, AC-14.2).** M14 attempt 1 scored 128/129. One tick after Spark was placed 30 rows north of the glitch (catch-up active), the verifier expected `endless.glitchSpeed` 18 (6 × 3), but the code reported base 6. Attempt 2 fixed it by computing the catch-up multiplier before moving the glitch and setting `glitchSpeed = v × mult`. It passed 129/129.
- **The glitch kills on contact, even when invulnerable (M14).** When `glitchY - player.y < 0.5` the sim calls `die('glitch')`. Harness calls such as `setGlitch(-100)`, `setGlitch(-1)` or `setGlitch(-500)` kill Spark on the same tick, so the intended state is never reached. Place the glitch just behind Spark (about -2, checked with `getState()`), or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows discarded by the glitch must not come back when `setGlitch` moves the front backward. M14 attempt 1 made this permanent.
- **Do not "fix" intended edges.** Spark stops at y = -5 in endless. A wall at (13, -6) is correct.
- **Endless tile bounds.** `tileAt` must return null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression after endless.** A classic reset must match a fresh page except `highScore`, which is a persistent maximum (7.11). That is not a bug.
