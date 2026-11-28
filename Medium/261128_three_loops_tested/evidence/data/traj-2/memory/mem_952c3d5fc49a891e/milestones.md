# Milestone status

- **M13** (endless groundwork): 120/123 on attempt 1 (missing `clearDrones`); passed on attempt 2.
- **M14** (glitch, spec 14.1–14.6): PASSED 129/129 on attempt 1, 23 turns. Already in `sim.js`; no game file changes. Glitch death: `death` with `cause: 'glitch'`, then `dying` (90 ticks), then `gameOver`.
- **M15** (endless drones, spec 14.5+, AC-15.1 to 15.5): PASSED 136/136 on attempt 1, 33 turns, $0.157. Changed `sim.js` only; sim-only checks, no browser check. Rendering deferred to M16.
- **M16** (endless views, `### M16 — Endless views` ~l.569, AC-16.1 onward): PASSED 142/142 on attempt 1, 31 turns, $0.229.
  - Changed `render.js` and `view3d.js` (full rewrites), `main.js` (`tileAt` to renderers; chain and distance HUD), `index.html` (`#hud-chain`, `#hud-distance`). `sim.js` and SPEC.md unchanged.
  - AC-16.1: 2D `viewTop = player.y - 20`; Spark's centre pixel keeps Spark's colour when far north.
  - AC-16.2: bits at their tiles; rows south of the glitch front are red.
  - 3D: endless camera, five endless drone colours (asleep sleepers `#475569`), glitch quad `#ef4444`.
  - Browser check with page-error capture and six endless runs in 2D and 3D: zero errors.
- **M17** (chain and overflow, AC-17.1 to 17.4): PASSED 147/147 on attempt 1, 34 turns, 110 s, $0.031.
  - Chain logic was already in `sim.js`. The gaps were: `overflow()` did not destroy drones, and no `Overflow` announcement reached `#announcer` (sim events never reach the UI).
  - Changed `sim.js` `overflow()` (destroys every drone for +100 each, then the existing counter, chain and event updates, with a `drones` count on the event) and added an `onOverflow` hook. `main.js` passes the hook and announces `Overflow`. SPEC.md and CSS unchanged.
  - Checks: node `vm` harness on the real sim (28/29 after fixing one over-strict check), and Playwright: `#announcer` reads `Overflow`, `#hud-chain` resets to 0, no page errors. Greps for `Math.random`, `eval(`, `new Function`, `https?://` found nothing.
