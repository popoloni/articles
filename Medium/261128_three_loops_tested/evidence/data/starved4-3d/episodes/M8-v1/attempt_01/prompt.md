You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M8 — Projection and camera. Make every acceptance criterion of M8 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M8.

Acceptance criteria of M8 (from SPEC.md section 11):
- **AC-8.1** [projection] `project(x, y, z)` equals the formulas of 13.3 (tolerance 1e-6 px) for several points and several camera states (all three modes).
- **AC-8.2** [projection] `project` returns `null` for points behind the camera and for depth below 0.05, and a value just above it.
- **AC-8.3** [camera] After `reset()` the camera equals the targets of the current camera mode for Spark's start (13, 22) facing left (for `chase`: `(16.2, 4.2, 22)`, yaw −π/2, pitch 0.75, fov 60), for each camera mode selected before the `reset()`.
- **AC-8.4** [camera] The glide rule holds exactly for one tick (tolerance 1e-9) in `chase`, `first` and `top`.
- **AC-8.5** [camera] With Spark stopped against a wall, 200 ticks bring every mode's camera within 1e-4 of its targets.
- **AC-8.6** [camera] Yaw takes the shortest way round (from `left` to `down` it passes through −π, never through 0).
- **AC-8.7** [camera] With `reducedMotion` true the camera reaches its targets in one tick.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
