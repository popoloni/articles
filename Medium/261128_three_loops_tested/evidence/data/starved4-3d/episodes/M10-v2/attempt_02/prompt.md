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
- AC-10.6 [timing]: step() must redraw the 3D scene synchronously while the view is 3d

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Methodology rules (policy v2):
- [R-HOOK] Treat SPEC.md section 6 as an API contract. Before finishing, write and run a short node + Playwright script that loads index.html?test=1, calls every SparkRun member listed in section 6 and checks every getState() field and its type. Fix any mismatch.
- [R-DOM] Check the DOM contract of SPEC.md section 9 in a real browser: element ids and attributes, overlay visibility per phase, keyboard and pointer input, and localStorage keys.
- [SELF-CHECK] Run `node selfcheck.mjs` (the public conformance kit in this workspace) before finishing and fix every problem it reports.
- [R-PROJ] Implement the projection of SPEC.md 13.3 as ONE pure function project(cam, W, H, point) and use it both for the hook view3d.project and for drawing. Check it against hand-computed examples before integrating: camera (0,0,0) yaw 0 pitch 0 fov 90 on a 100x100 canvas: world point (0,0,-10) -> (50,50) depth 10; (10,0,-10) -> (100,50); (0,10,-10) -> (50,0). Remember the near plane (depth < 0.05 gives null) and that yaw 0 looks toward -Z.
- [R-CAM] Implement SPEC.md 13.4 as pure functions targets(mode, player) and glide(cam, target, k). Write a node + Playwright script that, for each of the three modes, compares getCamera() after reset() and after exactly one step(1) with values you computed independently from the formulas (including the yaw wrap(), reducedMotion k=1, and the fact that reset() snaps but step() glides after the simulation update).
