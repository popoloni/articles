You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M1 — Foundation. Make every acceptance criterion of M1 pass and keep all criteria of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M1.

Acceptance criteria of M1 (from SPEC.md section 11):
- **AC-1.1** [quality] Opening `index.html` from `file://` (not in test mode) produces no page errors and no `console.error` within 2 s, and makes no requests other than `file:`, `data:` or `blob:` URLs.
- **AC-1.2** [hook-contract] `window.SparkRun` has the functions `reset`, `step`, `input`, `key`, `getState` and `debug.setPlayer`, `debug.setDrone`, `debug.setMode`, `debug.eatBits`, `debug.setScore`, `debug.setFlags`, `debug.kill`.
- **AC-1.3** [hook-contract] `getState()` contains every field of section 6 with the documented types, and returns an independent copy.
- **AC-1.4** [geometry] After `reset()`, `maze.tiles` equals the maze of 5.1 exactly, and `maze.width`/`maze.height` are 27/29.
- **AC-1.5** [geometry] `reset()` gives phase `ready`, `bitsRemaining` 233, `bitsEaten` 0, score 0, lives 3, level 1. `reset({phase:'playing', level:3, lives:5, score:1234})` honours every option.
- **AC-1.6** [timing] In test mode `tick` does not change during 500 ms of wall time; `step(10)` increases it by exactly 10.
- **AC-1.7** [timing] After `reset()`, the phase is `ready` after `step(119)` and `playing` after one more step.
- **AC-1.8** [dom] Every element of 9.1 exists with the required attributes.
- **AC-1.9** [dom] After `debug.setScore(1230)` and `step(1)`, `#score` reads `1230`; `#level` contains `1`; `#lives` has `data-lives="3"`.
- **AC-1.10** [timing] Outside test mode the page starts in phase `title`; after `Enter` it reaches `playing` within 3 s of wall time, and `tick` advances at 60 per second (±25%).
- **AC-1.11** [geometry] After `reset()`, entities match table 5.7 (positions, `dir`, states).
- **AC-1.12** [quality] The files of A2 exist; `index.html` links `css/style.css` and loads scripts from `js/` without `type="module"`; A3 holds.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
