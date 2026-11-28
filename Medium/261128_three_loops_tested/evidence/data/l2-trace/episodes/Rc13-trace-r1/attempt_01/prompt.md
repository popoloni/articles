You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M13 — Endless world. Make every acceptance criterion of M13 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M13.

Acceptance criteria of M13 (from SPEC.md section 11):
- **AC-13.1** [hook-contract] `reset({ mode: 'endless' })` gives `gameMode: 'endless'`, `lives` 1, `level` 1, `bitsRemaining` −1 and an `endless` object with every field of 14.10 and the right initial values; `SparkRun.endless.tileAt` exists; a classic `reset()` gives `gameMode: 'classic'` and `endless: null`.
- **AC-13.2** [generation] Chunk 0 is template `S`, and for several seeds the template sequence equals the `mulberry32(seed + 1000)` rule of 14.2.
- **AC-13.3** [generation] `tileAt` returns the template characters of generated chunks (drone markers as `.`), and `null` for rows `y > 0`, for `x` outside 0–26 and for rows not generated yet.
- **AC-13.4** [generation] Generation keeps `topRow > player.y − 40` false after every tick (at the start `topRow = −47`), generates no more chunks than needed, and logs `chunk` events.
- **AC-13.5** [movement] Spark starts at (13, −2) facing up, moves north at 7.5 tiles/s once playing, obeys walls and the side columns (no tunnel), and turns by the rules of 5.6.
- **AC-13.6** [scoring] Eating bits scores 10 each (at the start of a chain), increments `bitsEaten` and logs `bit` events with `value` and `chain`; a core scores 50 and starts an overload.
- **AC-13.7** [quality] Determinism: the same seed and inputs give identical states; different seeds give different worlds; after an endless game, a classic `reset()` gives exactly the classic starting state.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-13.4 [generation]: test crashed: page.evaluate: TypeError: S.debug.clearDrones is not a function | Steps the test took before failing (SparkRun calls, in order): SparkRun.reset({"mode":"endless","phase":"playing","seed":3}); SparkRun.debug.setFlags({"invulnerable":true,"freezeGlitch":true}); SparkRun.debug.clearDrones()
- AC-13.5 [movement]: test crashed: page.evaluate: TypeError: S.debug.clearDrones is not a function | Steps the test took before failing (SparkRun calls, in order): SparkRun.reset({"mode":"endless","seed":2}); SparkRun.debug.setFlags({"invulnerable":true,"freezeGlitch":true}); SparkRun.debug.clearDrones()
- AC-13.6 [scoring]: test crashed: page.evaluate: TypeError: S.debug.clearDrones is not a function | Steps the test took before failing (SparkRun calls, in order): SparkRun.reset({"mode":"endless","phase":"playing","seed":2}); SparkRun.debug.setFlags({"invulnerable":true,"freezeGlitch":true}); SparkRun.debug.clearDrones()

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
