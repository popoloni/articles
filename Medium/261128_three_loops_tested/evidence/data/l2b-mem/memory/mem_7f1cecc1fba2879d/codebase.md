# SPARK RUN codebase (workspace root)

- `SPEC.md`: the spec. Read-only, about 73 KB, so read it in ranges. Acceptance criteria are in §11. Endless mode is §14 (milestones M13–M20, headed `### M14 — ...` etc.; grep for the milestone heading).
- `index.html`: scripts load with `defer`. `js/endless.js` must load before `js/sim.js`.
- `js/sim.js` (~1050 lines): IIFE, no DOM, no wall clock. Classic `MAZE`, `mulberry32`, `speedTable`, `modeSchedule`, `overloadDuration`, `createSim` (~line 123), `tickOnce` (~750), `reset` (~796), `step` (~839), `input` (~846), `getState` (~911), `window.SparkSim`.
- Endless code in sim.js: `resetEndlessPositions`, `endlessTile` (~189), `updateSpark`, `endlessEat`, `updateDistance`, `addChunk`, `tileYOf`/`tileXOf`.
- `endlessPlayingTick` (~670) runs one playing tick in §14.4 order: Spark move and collect, glitch move and contact, drones (none before M15), overload timer. The glitch step is around line 690.
- `sim.debug` (near the end of sim.js) holds the test hooks, such as `setDrone`, `clearDrones`, `setGlitch`, `freezeGlitch`, `setChain`. Keep every hook a no-op in classic mode and make it emit no events and change no score.
- `js/endless.js`: 7 chunk templates S, A–F (27 columns × 16 rows, §14.11), a seeded generator, and loadout rules. Pure data and functions.
- `js/main.js`: real-time loop, input, HUD, overlay, 3D controls, test hook. `TEST_MODE` is on when the URL has `test=1`. `window.SparkRun` (~line 280) has `reset`, `step` (wraps `sim.step`), `getState`, `debug` and `endless.tileAt`. `debug` is built by wrapping every key of `sim.debug`, so a new sim hook is exposed automatically.
- `js/render.js`, `js/view3d.js`: read only classic `s.tiles` and `s.drones`. Endless state is not drawn. The 3D `step()` has no try/catch.
- `js/audio.js`: audio.

Reset and state:
- `reset({ mode: 'endless' })` starts an endless game. A plain `reset()` starts a classic game.
- `getState()` returns `gameMode`, plus an `endless` object (null in classic). The M13 `endless` object has 17 fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop. M14 added `freezeGlitch` as a flag, set in `reset` and `setFlags`.
- Initialise every field you add to a state object. Otherwise it stays `undefined` (M13 `distance`).
