# Pitfalls that failed the verifier (and near-misses)

1. **Missing debug hook** (M13): `S.debug.clearDrones` did not exist. Grep every debug call in the criteria against `sim.debug` keys.
2. **Self-checks missed the public surface** (M13): test `window.SparkRun.*`, `getState`, `endless` and DOM ids too.
3. **Harness/geometry errors, not game bugs** (most wasted turns, M13–M18):
   - Spark stops at the column-13 wall (row -5).
   - `setGlitch` must start south of Spark; north of it kills Spark at once.
   - A sleeper on Spark's tile wakes immediately; lancers sight only 12 tiles.
   - `setPlayer` extending the world spawns chunk drones: count by drone id. `givePower` emits its own `powerup`.
   - Off-by-one: a timer read in the same tick as a set. Trace per tick before calling it a game bug.
4. **Endless renderer crash**: looping over `s.tiles[r][c]` throws in endless. Guard on `gameMode` or use `tileAt`.
5. **Glitch death**: `die` -> `dying` (90 ticks) -> `gameOver`. Glitch contact still kills with `invulnerable` on (AC-14.3); do not "fix" it. Long soaks must keep Spark away from the glitch (M20).
6. **Browser false alarm** (M16): row -81 was above the canvas. Print failing cells and screen positions before changing the renderer.
7. **Unverified surfaces**: any render, overlay or hook change needs a Playwright check with page-error capture (M15 skipped it).
8. **Event emitted but never shown** (M17, M18): `emit()` only records. Announce/show/display criteria need a hook in `create(hooks)`, a call in the sim, and wiring in `main.js`.
9. **"Destroy all" left entities alive** (M17): call `removeDrone` for each and apply its score.
10. **Wrong harness assumptions** (M17, M18): `reset` leaves phase `ready`; `spawnDrone` needs full names; `found.dir` points A to B. Read the sim code first.
11. **New tile/state not wired** (M18): `endlessEat` handled only `.`/`o`; `endlessState` hard-coded `beam`/`fire`/`power`. A new pickup needs the eat path and the state output.
12. **Hung click on an on-screen control** (M19): `page.click('#dpad .dp-left')` timed out; cause not recorded, harness fixed. Confirm the element is visible and interactable before retrying.
13. **Stored values** (M19): validate localStorage input; do not write invalid values back.
14. **Counting `s.events`** (M20, harness bug): `emit` keeps only the last 50 events, so counting events by rescanning `s.events` each tick double-counts. Count through a hook or per-tick delta.
15. **Determinism diffs** (M20): `highScore` differs between fresh and used sims because it is persisted by design. Exclude `highScore` and `events` from state comparisons.
