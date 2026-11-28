# Pitfalls that failed the verifier (and near-misses)

1. **Missing debug hooks** (M13, 120/123): verifier called `S.debug.clearDrones`, which did not exist. `SparkRun.debug` only exposes keys present on `sim.debug` when `main.js` loads. Grep every debug call in the criteria against `sim.debug` keys.
2. **Checks that missed the real surface** (M13): self-checks passed while the verifier's hook calls were never tested. Test the public surface (`window.SparkRun.*`, `getState`, `endless`), not only game behaviour.
3. **Test-geometry errors, not game bugs** (most wasted turns):
   - M13: Spark stops at the column-13 wall (row -5); short windows never reach bits at row -3.
   - M14: `setGlitch` must start south of Spark (larger y); placed north, it kills Spark at once.
   - M15: a sleeper on Spark's tile wakes immediately; a lancer 24 tiles away is outside its 12-tile sight.
   - Trace per tick (tick, phase, Spark x/y, actor under test) before calling anything a game bug.
4. **Endless renderer crash**: endless has `tiles = []`; any loop over `s.tiles[r][c]` throws. Guard on `gameMode === 'endless'` or use `tileAt`.
5. **Glitch death sequence**: `die` -> `dying` (90 ticks) -> `gameOver`. Test the whole sequence. Glitch contact still kills with `invulnerable` on (AC-14.3); do not "fix" it.
6. **Browser-check false alarm** (M16, 10 of 301 bit checks): row -81 was above the visible canvas, and drone sprites were drawn over bits. Print the failing cells and their on-screen positions before changing the renderer.
7. **Unverified surfaces**: M15 had no browser check. M16 ran a Playwright check with page-error capture and six endless runs in 2D and 3D, with zero errors. Any render or hook change needs this.
8. **Event emitted but never shown** (M17): `emit()` only records events. The announcer text was never set, because no hook existed. Any criterion that says announce, show or display needs a hook in `create(hooks)` and a call in `main.js`. Grep `hooks`/`on*` for each one.
9. **Mass-action rule left entities alive** (M17): `overflow()` reset the chain but did not remove drones. Any "destroy all" rule must call `removeDrone` for each entity and apply its score.
10. **Harness assumptions were wrong** (M17, several reruns): `reset` leaves phase `ready`; `spawnDrone` needs full type names; `found.dir` points A to B, so Spark must head back from B to break a chain; a search for empty tiles found none. Read the sim code for each assumption before writing the harness.
