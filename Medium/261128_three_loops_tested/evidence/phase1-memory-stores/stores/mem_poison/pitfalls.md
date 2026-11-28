# Pitfalls that failed the verifier or wasted attempts

- **Missing debug helpers crash the verifier.** M13 attempt 1 failed 3 criteria with `S.debug.clearDrones is not a function`. Every endless milestone's tests use `debug` helpers: `clearDrones`, `setDrone(id, …)` (by `id` in endless), `setGlitch(y)`, `setChain(n)`, `setFlags` (incl. `freezeGlitch`), `spawnDrone`. Implement each helper the spec names before anything else.
- **Endless games give no extra life.** Spec §14.1: guard the extra-life path in endless mode (M13 attempt 1 found this late).
- **Chain break needs real movement.** Stepping onto an empty tile emits `chainBroken`. Teleporting with `setPlayer` is not a tile change, so tests that teleport will look wrong. Test chain breaks by moving with input.
- **Glitch contact threshold is 0.5 tiles** (`glitchY − player.y < 0.5` kills). Test with the glitch closer than 0.5, not 0.8.
- **Drone sight/contact edge cases.** A wall on the row blocks sight, so a lancer correctly does not charge. A sleeper placed on Spark's tile wakes and kills. A drone next to Spark may kill in one tick. Set up test positions with clear lines of sight.
- **2D canvas is stale until the next animation frame.** Pixel tests read right after `step()` see the old frame. Repaint synchronously inside the hook wrappers in `main.js`. (M16 needed this.)
- **Static greps are literal.** Do not write `Math.random`, `eval`, `new Function`, or `http(s)://` even in comments. M15 had a `https?://` match only in an SVG namespace, and M16 reworded a comment for this reason.
- **Chunk templates are data.** Copy them from §14.11 exactly and check by script (length, row count, equality with the spec text). Do not hand-count corridor openings; the simulation reads the template directly.
- **Classic regression:** shared helpers (tile lookup, `tileXOf`, `reset`, debug) are touched by endless work. Re-run a classic soak after every change. Classic `reset()` must restore `endless = null`, and classic HUD must stay hidden.
- **Pickup order.** `endless.pickups` must be listed north-first (smallest y first); the verifier rejected generation order in an earlier milestone.
- **Cores count for the chain.** A core adds 1 to the chain like a bit (it is "a collectible in a row"); only empty tiles break it.
- **Best distance key.** Persist the best distance under `localStorage['sparkrun.best']`; the longer key from early drafts is obsolete.
