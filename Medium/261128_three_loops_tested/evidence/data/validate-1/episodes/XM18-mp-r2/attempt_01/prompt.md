You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M18 — Power-ups. Make every acceptance criterion of M18 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M18.

Acceptance criteria of M18 (from SPEC.md section 11):
- **AC-18.1** [power] Loadout default, custom and invalid; pickup types follow `loadout[(j + k) % 3]`; `pickups` lists them.
- **AC-18.2** [power] Collecting activates the power-up for 360 ticks (event `powerup`, announcement); the timer counts only `playing` ticks and ends with `powerEnd`; a further pickup is a big bit (+60 ticks up to 600, +50 score).
- **AC-18.3** [power] Laser: `beam` follows Spark's direction up to 12 tiles and stops at walls; drones in it are destroyed for 100 points.
- **AC-18.4** [power] Freeze quarters drone speeds; bomb turns a deadly contact into an explosion of radius 4 and also explodes when time runs out.
- **AC-18.5** [power] Stealth: no death on contact, hunters wander, lancers are not sighted. Fire: burning trail for 120 ticks destroys drones, contacts destroy drones.
- **AC-18.6** [power] Magnet eats the bits within Manhattan distance 3 every tick.
- **AC-18.7** [render] 3D: pickups are drawn at `(x, 0.3, y)` in their type colours.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_map (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN, lane `main`)

Files: `index.html`, `css/style.css`, `js/audio.js`, `js/chunks.js`, `js/sim.js`, `js/main.js`, `js/render.js` (2D canvas), `js/view3d.js` (3D canvas).
- Scripts load as classic `<script src=... defer>` tags, `chunks.js` before `sim.js`. Keep it that way (file:// must work).
- `js/chunks.js`: OVERFLOW chunk templates S, A–F (SPEC §14.11), 16 rows x 27 cols, row 0 first.
- `js/sim.js`: one `createSim` closure. Key spots: `newWorld(seed, loadout)` (~line 396, chunk RNG `mulberry32(seed+1000)`), `endlessState()` (~1047, the state object the hook exposes), `reset(opts)` (branches on `opts.mode`; classic reset must set `endless` to null), `playingTick` (dispatches to the endless tick), `debug` object (test helpers), returned API `{s, reset, step, input, key, getState, debug, ...}`.
- Tile lookup and walkability dispatch on game mode; `tileXOf` is defined inside `createSim` because the endless world has no tunnel wrap.
- `js/main.js`: builds `window.SparkRun` (spec §6 hook). `SparkRun.endless.tileAt` wraps `sim.endlessTileAt`. Hook wrappers call `reset`/`step`/etc. and then redraw the 2D and 3D views synchronously. HUD toggling is by game mode.
- `js/render.js` and `js/view3d.js` take colours by name (drone `type` string → colour). New drone types need entries in both.
- Adding markup: HUD elements live in `index.html` (`#hud-chain`, `#hud-distance` for endless).
