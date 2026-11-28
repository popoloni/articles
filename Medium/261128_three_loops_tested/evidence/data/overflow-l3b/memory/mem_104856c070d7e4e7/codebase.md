# Codebase map (SPARK RUN, lane `main`)

Files: `index.html`, `css/style.css`, `js/audio.js`, `js/chunks.js`, `js/sim.js`, `js/main.js`, `js/render.js` (2D canvas), `js/view3d.js` (3D canvas).
- Scripts load as classic `<script src=... defer>` tags, `chunks.js` before `sim.js`. Keep it that way (file:// must work).
- `js/chunks.js`: OVERFLOW chunk templates S, A–F (SPEC §14.11), 16 rows x 27 cols, row 0 first.
- `js/sim.js`: one `createSim` closure. Key spots: `newWorld(seed, loadout)` (~line 396, chunk RNG `mulberry32(seed+1000)`), `endlessState()` (~1047, the state object the hook exposes), `reset(opts)` (branches on `opts.mode`; classic reset must set `endless` to null), `playingTick` (dispatches to the endless tick), `debug` object (test helpers), returned API `{s, reset, step, input, key, getState, debug, ...}`.
- Tile lookup and walkability dispatch on game mode; `tileXOf` is defined inside `createSim` because the endless world has no tunnel wrap.
- `js/main.js`: builds `window.SparkRun` (spec §6 hook). `SparkRun.endless.tileAt` wraps `sim.endlessTileAt`. Hook wrappers call `reset`/`step`/etc. and then redraw the 2D and 3D views synchronously. HUD toggling is by game mode.
- `js/render.js` and `js/view3d.js` take colours by name (drone `type` string → colour). New drone types need entries in both.
- Adding markup: HUD elements live in `index.html` (`#hud-chain`, `#hud-distance` for endless).
