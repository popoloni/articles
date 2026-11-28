You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M5 — Progression. Make every acceptance criterion of M5 pass and keep all criteria of earlier milestones (M1, M2, M3, M4) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M5.

Acceptance criteria of M5 (from SPEC.md section 11):
- **AC-5.1** [scoring] The bonus appears when `bitsEaten` reaches 60 (not at 59) as `{ name: 'Battery', value: 100, tileX: 13, tileY: 16, ticksLeft: 540 }`.
- **AC-5.2** [scoring] A second bonus appears when `bitsEaten` reaches 150.
- **AC-5.3** [timing] The bonus disappears after 540 ticks with a `bonusExpired` event.
- **AC-5.4** [scoring] Spark reaching the bonus tile scores its value, removes it, and logs `bonusEaten`.
- **AC-5.5** [scoring] Bonus name and value follow table 8.5 for levels 1, 2, 3, 4, 5, 7, 9, 11, 13 and 20.
- **AC-5.6** [scoring] Reaching 10,000 points awards one extra life (`extraLife` event, `extraLifeAwarded`); reaching 20,000 does not award another.
- **AC-5.7** [movement] Speeds follow table 8.1 on levels 1, 2, 4, 5 and 9 for Spark, active drones, frightened drones and the tunnel zone.
- **AC-5.8** [rules] The mode schedule follows table 8.2 on levels 2 and 5, including `modeTicksLeft = -1` in the final chase.
- **AC-5.9** [rules] Release thresholds follow table 8.4 on levels 2 and 3.
- **AC-5.10** [rules] Overdrive: with ≤ 20 collectibles left the hunter's speed is 7.35 on level 1, with ≤ 10 it is 7.7, and in scatter mode its target is Spark's tile.
- **AC-5.11** [rules] After a lost life, docked drones are released 60, 180 and 300 playing ticks after play resumes (±2).
- **AC-5.12** [rules] A new level keeps the score, restores the maze and uses that level's tables.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
