You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M10 — Dynamic visuals. Make every acceptance criterion of M10 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M10.

Acceptance criteria of M10 (from SPEC.md section 11):
- **AC-10.1** [render] Frightened drones are `#334155`; while `overload.flashing` they alternate with `#ffffff` every 15 ticks; returning drones are small white dots.
- **AC-10.2** [render] An eaten bit is no longer drawn; an eaten core likewise.
- **AC-10.3** [render] During `dying` Spark shrinks per 13.5 and disappears after 60 ticks.
- **AC-10.4** [render] A bonus is drawn at its tile in `#fb923c`.
- **AC-10.5** [render] During `levelComplete` the wall tops flash white every 15 ticks, and do not when reduced motion is on.
- **AC-10.6** [timing] Automatic drawing: in 3D view `stats().draws` increases with real time and after every `step()`; in 2D view it does not increase.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-10.3 [render]: 0 ticks into dying: pixel at 0.75×full radius should still be Spark's colour
- AC-10.5 [render]: wall top at 0 ticks into levelComplete: pixel at projected (12.8, 12.8) is rgb(255,255,255), expected rgb(22,101,52)

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
