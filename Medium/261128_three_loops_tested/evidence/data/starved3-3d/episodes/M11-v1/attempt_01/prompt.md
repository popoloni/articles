You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M11 — Shell integration. Make every acceptance criterion of M11 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M11.

Acceptance criteria of M11 (from SPEC.md section 11):
- **AC-11.1** [dom] Real-time play (not test mode) in 3D view from `file://`: `Enter` starts, Spark moves with the keyboard, no errors, the HUD works.
- **AC-11.2** [input] A swipe on `#view3d` and the d-pad set `nextDir` in 3D view.
- **AC-11.3** [a11y] The announcements of 13.1 are made; `#view3d` keeps its `aria-label`.
- **AC-11.4** [dom] At 390×844 and 1440×900 `#view3d` lies fully inside the viewport with no horizontal scroll.
- **AC-11.5** [dom] The overlay (`READY`, `PAUSED`, `GAME OVER`) remains visible and correct in 3D view.
- **AC-11.6** [quality] The 3D view does not change the game: for seeds 1 to 3 a fixed 600-tick scripted input sequence ends in the same `getState()` with the view `3d` (any camera mode) as with `2d`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
