You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M3 — Drones. Make every acceptance criterion of M3 pass and keep all criteria of earlier milestones (M1, M2) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M3.

Acceptance criteria of M3 (from SPEC.md section 11):
- **AC-3.1** [ai] In chase mode the hunter's target is Spark's tile.
- **AC-3.2** [ai] In chase mode the scout's target is Spark's tile + 4 × Spark's direction vector, for all four directions.
- **AC-3.3** [ai] In chase mode the pincer's target is `2 × hero − hunterTile`.
- **AC-3.4** [ai] In chase mode the drifter targets Spark when farther than 6 tiles and its corner (0, 30) when 6 or fewer tiles away.
- **AC-3.5** [ai] In scatter mode the four targets are the four scatter corners.
- **AC-3.6** [ai] At a junction an active drone picks the neighbour closest to its target, never reverses, and breaks ties in the order up, left, down, right.
- **AC-3.7** [rules] During 1,500 ticks of normal play, no active drone reverses except on a tick where the mode switches.
- **AC-3.8** [timing] Level 1 schedule: scatter for the first 360 playing ticks, then chase for 1,320, then scatter again (±1 tick); `modeTicksLeft` counts down.
- **AC-3.9** [rules] At a mode switch, every drone that was active before and after the switch has reversed.
- **AC-3.10** [movement] An active drone on level 1 moves at 7.0 tiles/s (`speed` field, and path length over 60 ticks ±0.3).
- **AC-3.11** [movement] An active drone in the tunnel zone on level 1 has speed 3.5.
- **AC-3.12** [rules] Level 1 release: scout leaves within 5 playing ticks; pincer stays docked until `bitsEaten` ≥ 30 and leaves within 2 ticks after; drifter likewise at 60.
- **AC-3.13** [rules] With no collectible eaten, the pincer is released after 240 playing ticks and the drifter after a further 240 (±2).
- **AC-3.14** [rules] A leaving drone passes the gate at `x = 13` and becomes `active` with `dir = left` on (13, 10).
- **AC-3.15** [rules] Touching an active drone kills Spark: phase `dying`, lives −1, event `death`; 90 ticks later phase `ready` with entities back at their starting positions and eaten bits still eaten.
- **AC-3.16** [rules] Losing the last life leads to `gameOver` 90 ticks after death.
- **AC-3.17** [rules] During 1,500 ticks of play, drones in states `active`, `frightened` and `returning` only occupy walkable tiles (5.3).

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
