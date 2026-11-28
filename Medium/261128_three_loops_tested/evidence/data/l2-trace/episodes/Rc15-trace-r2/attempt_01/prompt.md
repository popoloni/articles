You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M15 — Endless drones. Make every acceptance criterion of M15 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M15.

Acceptance criteria of M15 (from SPEC.md section 11):
- **AC-15.1** [hook-contract] Drones spawn from the markers of generated chunks with increasing ids, their type, start `dir` and state; `drones` is ordered by `id`; `spawnDrone`, `clearDrones` and `setDrone(id, …)` work.
- **AC-15.2** [ai] Hunter: speed 6.5, target = Spark's tile, decision rule 7.5.
- **AC-15.3** [ai] Sleeper: asleep and harmless when far, wakes at Manhattan distance ≤ 6, sleeps again beyond 12.
- **AC-15.4** [ai] Lancer: idle until sighted along a clear row or column within 12 tiles, charges at 10 tiles/s in a straight line, stops at a wall; never sighted through walls.
- **AC-15.5** [ai] Faller (speed 4, prefers down, side rule) and sweeper (speed 5, horizontal, reverses at walls).
- **AC-15.6** [rules] Collisions: an active drone kills (`cause: 'drone'`), `invulnerable` protects, asleep drones are harmless; a core frightens active drones (speed 4), caught drones are destroyed and score 150, 300, 600, 1200.
- **AC-15.7** [glitch] Drones reached by the glitch are destroyed with `droneLost` events, and drones never move into discarded rows.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-15.3 [ai]: an asleep sleeper on Spark's tile is harmless: expected "playing", got "dying" | Steps the test took before failing (SparkRun calls, in order): SparkRun.debug.clearDrones(); SparkRun.step(30); SparkRun.debug.setPlayer(1, -5, "left"); SparkRun.debug.spawnDrone("sleeper", 8, -5); SparkRun.step(20); SparkRun.debug.setDrone(7, {"tileX":7,"tileY":-5}); SparkRun.step(1); SparkRun.debug.setDrone(7, {"tileX":13,"tileY":-5,"state":"active"}); SparkRun.step(1); SparkRun.debug.setDrone(7, {"tileX":14,"tileY":-5,"state":"active"}); SparkRun.step(1); SparkRun.debug.clearDrones(); SparkRun.debug.setFlags({"invulnerable":false,"freezeDrones":true}); SparkRun.debug.spawnDrone("sleeper", 1, -5); SparkRun.step(5)

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
