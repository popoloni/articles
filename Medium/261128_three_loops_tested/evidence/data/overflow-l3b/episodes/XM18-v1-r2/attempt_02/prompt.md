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

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-18.1 [power]: seed 3: pickups (generation order, type = loadout[(j + k) % 3]): expected [{"x":22,"y":-27,"type":"fire"},{"x":14,"y":-43,"type":"stealth"},{"x":10,"y":-56,"type":"magnet"},{"x":10,"y":-72,"type":"fire"},{"x":14,"y":-91,"type":"stealth"},{"x":10,"y":-104,"type":"magnet"},{"x":22,"y":-123,"type":"fire"},{"x":10,"y":-136,"type":"stealth"},{"x":10,"y":-152,"type":"magnet"},{"x":6,"y":-171,"type":"fire"}], got []
- AC-18.2 [power]: collecting the pickup activates a power-up
- AC-18.3 [power]: test crashed: page.evaluate: TypeError: S.debug.givePower is not a function
- AC-18.4 [power]: test crashed: page.evaluate: TypeError: S.debug.givePower is not a function
- AC-18.5 [power]: test crashed: page.evaluate: TypeError: S.debug.givePower is not a function
- AC-18.6 [power]: test crashed: page.evaluate: TypeError: S.debug.givePower is not a function
- AC-18.7 [render]: magnet pickup at (22, -27): pixel at projected (507.6, 321.0) is rgb(229,231,235), expected rgb(96,165,250)

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
