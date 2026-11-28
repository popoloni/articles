You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M9 — Static scene. Make every acceptance criterion of M9 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M9.

Acceptance criteria of M9 (from SPEC.md section 11):
- **AC-9.1** [render] In `top` mode, pixels at the projected centres of wall tops are `#166534`, and at projected corridor centres with no collectible (`' '` tiles) are `#06120c`.
- **AC-9.2** [render] Bits and cores are drawn at the projected positions in their colours (sampled at several positions).
- **AC-9.3** [render] Spark and all four drones are drawn in their colours at their projected positions; sprite radius matches `radius · f / depth` (±1.5 px).
- **AC-9.4** [render] In `first` mode facing a wall, the pixel at the canvas centre has the side-face colour: `#22c55e` for a north/south face, `#15803d` for an east/west face.
- **AC-9.5** [render] A drone directly behind a one-tile wall is not visible (occlusion); the same drone in the open is.
- **AC-9.6** [render] Of two overlapping sprites the nearer one is on top.
- **AC-9.7** [render] The gate is drawn `#f59e0b` in `top` mode; the canvas background outside the maze is `#06120c`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
