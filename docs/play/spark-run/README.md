# SPARK RUN — the playable build

This is the game built by one of the three-loop v2 runs (trajectory `v22`): Claude Haiku agents wrote every line from `spec/SPEC.md`, milestone by milestone, under the three-loop controller. It passes all 165 acceptance tests and an automated playthrough on desktop and on a simulated phone, with no console errors.

## Play

Open `index.html` in a browser. It is plain HTML, CSS and JavaScript with no build step and no external resources, so it also runs straight from disk (`file://`). To put it online, publish this folder on any static host, for example GitHub Pages.

| Action | Keyboard | Phone |
| --- | --- | --- |
| Classic maze | Enter or Space on the title screen | *Play SPARK RUN* button |
| OVERFLOW, the endless mode | E on the title screen | *Play OVERFLOW* button |
| Move | Arrows or WASD | swipe, or the on-screen pad |
| 3D view on/off | V | |
| Change 3D camera (top-down, chase, first person) | C | |
| Pause / mute | P / M | |

## What was changed by hand

There was one change, shown line by line in `HAND_CHANGES.diff`. It adds two tap-to-start buttons on the title screen and a title-screen button on the game-over screen, about 20 lines in `js/main.js` and `css/style.css`. The spec only defined keyboard start keys, so on a phone there was no way to begin a game. Everything else is exactly as the agents built it.

## Files

| File | What it does |
| --- | --- |
| `js/sim.js` | the simulation: maze, Spark, drones, OVERFLOW world, glitch, chains, power-ups (no DOM) |
| `js/endless.js` | the OVERFLOW chunk templates and the seeded generator |
| `js/render.js` | the 2D canvas renderer |
| `js/view3d.js` | the 3D view and its three cameras |
| `js/main.js` | game loop, input, HUD, overlays and the `window.SparkRun` test hook |
| `js/audio.js` | sound effects |

## Known issues

- In the 3D chase camera, a fast turn can lose sight of Spark for a moment. This is a gap in the spec, not a coding error.
- The spec says the best distance in OVERFLOW should update live. This build does it correctly, but no test checks it: 4 of the 13 complete builds from the experiment do not do it and still pass all 165 tests.

SPARK RUN is an original game. OVERFLOW is inspired by *Pac-Man 256* but uses none of that game's names, characters, art, maze, sounds or text.
