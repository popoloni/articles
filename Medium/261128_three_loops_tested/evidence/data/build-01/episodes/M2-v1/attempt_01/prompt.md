You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M2 — Spark. Make every acceptance criterion of M2 pass and keep all criteria of earlier milestones (M1) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M2.

Acceptance criteria of M2 (from SPEC.md section 11):
- **AC-2.1** [movement] Moving left from (20, 4) on level 1 for 60 ticks moves Spark 7.5 tiles (±0.25) and keeps `y = 4`.
- **AC-2.2** [movement] Spark moving left from (1, 4) stays at `x = 1` with `moving = false`.
- **AC-2.3** [movement] From (8, 4) moving left with `nextDir = down` set immediately, Spark turns down at column 5 (`x = 5` exactly, `y > 4`, `dir = down`) within 60 ticks.
- **AC-2.4** [movement] `input` of the opposite direction reverses Spark on the next tick, away from tile centres.
- **AC-2.5** [movement] From (2, 13) moving left, Spark wraps through the tunnel within 60 ticks (`x > 20`, `y = 13`) and `tileX` always stays within 0–26.
- **AC-2.6** [movement] Spark on (13, 10) with `nextDir = down` never enters the gate.
- **AC-2.7** [scoring] Each bit Spark passes is removed and adds exactly 10 points; `bitsEaten` and `bitsRemaining` change accordingly.
- **AC-2.8** [scoring] Eating the core at (1, 2) adds 50 points, removes it, and logs a `core` event.
- **AC-2.9** [scoring] During 600 ticks of play with changing inputs, `bitsRemaining` always equals the number of `.` and `o` in `maze.tiles`.
- **AC-2.10** [rules] Eating the last collectible gives phase `levelComplete`; 120 ticks later the level is 2, the phase is `ready`, the maze is restored (233), and score and lives are kept.
- **AC-2.11** [timing] Two fresh pages with the same seed and the same `input`/`step` script produce identical `getState()` after 1,200 ticks.
- **AC-2.12** [movement] Spark's speed while moving is 7.5 on level 1, 8.5 on level 2 and 9.0 on level 5.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
