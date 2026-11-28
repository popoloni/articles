# Pitfalls that failed the verifier

- **Missing debug hook crashes criteria.** M13 attempt 1 passed 120/123, but AC-13.4/13.5/13.6 crashed with `S.debug.clearDrones is not a function`. Fix: add the function to `sim.debug`. Since main.js wraps every debug key, a verifier-called name missing from sim.debug becomes a crash, not a soft fail.
- **Before coding, grep the verifier's names.** Search the workspace for each `debug.*` name the verdict mentions. Attempt 2 found the endless mode was already in place and only needed the missing hook, so it passed 123/123.
- **Re-check endless tiles for `y > 0` and `x` outside 0–26.** `tileAt` must return null there and for ungenerated rows.
- **Classic regression after endless.** A classic reset must match a fresh page except for `highScore`, which is a persistent maximum (7.11), so it is not a bug.
- **Spark stops at y = -5 in endless.** A wall at (13, -6) is correct, so do not "fix" it.
