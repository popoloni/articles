You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M6 — Shell, audio, input and accessibility. Make every acceptance criterion of M6 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M6.

Acceptance criteria of M6 (from SPEC.md section 11):
- **AC-6.1** [dom] Outside test mode the page opens in `title` with the title overlay; `Enter` shows `READY`; in `playing` the overlay is hidden.
- **AC-6.2** [input] Real keyboard events (arrows and WASD) set `nextDir`.
- **AC-6.3** [dom] `KeyP` pauses (overlay `PAUSED`, nothing moves, mode timer frozen, `#pause` `aria-pressed="true"`); `KeyP` or `Escape` resumes.
- **AC-6.4** [audio] `KeyM` toggles `audio.muted` and `#mute` `aria-pressed`; the setting survives a reload.
- **AC-6.5** [audio] `audio.lastSfx` becomes `bit`, `core`, `droneEaten` and `death` when those events happen.
- **AC-6.6** [audio] Without Web Audio support the page loads and plays without errors and reports `audio.available = false`.
- **AC-6.7** [persistence] After a game over with 5,000 points, `localStorage['sparkrun.highScore']` is `5000`, and after a reload `highScore` and `#high-score` show 5000.
- **AC-6.8** [dom] In `gameOver`, `Enter` goes to `title`; `Enter` again starts a new game (score 0, lives 3, level 1).
- **AC-6.9** [a11y] `#announcer` announces `Ready`, `Paused` and `Game over`.
- **AC-6.10** [a11y] With reduced motion emulated, `reducedMotion` is true.
- **AC-6.11** [input] On a touch device the d-pad is visible and pressing a button sets `nextDir`; a swipe on the canvas sets `nextDir`.
- **AC-6.12** [dom] At 390×844 and 1440×900 the canvas lies fully inside the viewport, there is no horizontal scroll, and with `devicePixelRatio` 2 the backing store is about twice the CSS size.
- **AC-6.13** [quality] `step(3600)` completes in under 1.5 s.
- **AC-6.14** [quality] 20,000 ticks of random input across several levels raise no errors, and the invariants of N4 hold throughout.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
