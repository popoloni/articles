You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M4 — Overload. Make every acceptance criterion of M4 pass and keep all criteria of earlier milestones (M1, M2, M3) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M4.

Acceptance criteria of M4 (from SPEC.md section 11):
- **AC-4.1** [rules] Eating a core starts an overload: `active`, `ticksLeft` = 420 on level 1, active drones become `frightened` and reverse.
- **AC-4.2** [movement] Frightened drones on level 1 have speed 4.5 and `target = null`; Spark's speed is 8.0 during overload.
- **AC-4.3** [ai] Frightened movement is deterministic for a given seed.
- **AC-4.4** [timing] `flashing` is false while `ticksLeft > 120` and true while `ticksLeft ≤ 120`.
- **AC-4.5** [rules] When the overload ends, frightened drones become `active`, and the mode schedule did not advance during the overload.
- **AC-4.6** [scoring] Catching four frightened drones in one overload scores 150, 300, 600 and 1200; each becomes `returning` with target (13, 10) and speed 14.
- **AC-4.7** [rules] A returning drone goes back through the gate (`entering`), then `leaving`, then `active`, within 15 s.
- **AC-4.8** [rules] Touching a frightened or returning drone never kills Spark.
- **AC-4.9** [scoring] A second core during an overload restarts the duration and resets the chain to 150.
- **AC-4.10** [timing] Overload duration follows table 8.3 for levels 2, 3, 4, 5, 6, 8, 9 and 12.
- **AC-4.11** [rules] Docked drones stay `docked` when an overload starts.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
