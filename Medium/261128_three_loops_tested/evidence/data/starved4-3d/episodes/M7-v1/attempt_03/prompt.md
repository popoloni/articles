You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M7 — 3D shell. Make every acceptance criterion of M7 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M7.

Acceptance criteria of M7 (from SPEC.md section 11):
- **AC-7.1** [hook-contract] `SparkRun.view3d` has the functions `getView`, `setView`, `getCameraMode`, `setCameraMode`, `getCamera`, `project`, `render`, `pixel`, `stats`; initially `getView()` is `'2d'` and `getCameraMode()` is `'chase'`; `getCamera()` returns the six numeric fields.
- **AC-7.2** [dom] `#view3d` (a `<canvas>` with `role="img"` and an `aria-label` starting `SPARK RUN 3D view`), `#view-toggle` (`aria-pressed="false"`) and `#camera-cycle` (`data-camera="chase"`) exist; initially `#game` is visible and `#view3d` hidden.
- **AC-7.3** [dom] `setView('3d')` shows `#view3d`, hides `#game`, sets `#view-toggle` `aria-pressed="true"`; `setView('2d')` restores it. Clicking `#view-toggle` toggles.
- **AC-7.4** [input] `KeyV` (real keyboard and `SparkRun.key`) toggles the view; `KeyC` cycles `chase → first → top → chase`, keeping `#camera-cycle` `data-camera` equal to `getCameraMode()`; clicking `#camera-cycle` cycles too.
- **AC-7.5** [persistence] `sparkrun.view` and `sparkrun.camera` are written and restored after a reload; invalid stored values are ignored and the defaults apply.
- **AC-7.6** [quality] View and camera changes do not alter `tick`, `events` or any game state, and `reset()` keeps the view and camera mode; no page errors.
- **AC-7.7** [dom] At `devicePixelRatio` 2 the `#view3d` backing store is about twice its CSS size (±2 px), its CSS size equals that of `#game`, and this holds after a window resize.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-7.1 [hook-contract]: view3d members missing: SparkRun.view3d
- AC-7.2 [dom]: #view3d missing
- AC-7.3 [dom]: test crashed: page.evaluate: TypeError: Cannot read properties of undefined (reading 'setView')
- AC-7.4 [input]: test crashed: page.evaluate: TypeError: Cannot read properties of undefined (reading 'getView')
- AC-7.5 [persistence]: test crashed: page.evaluate: TypeError: Cannot read properties of undefined (reading 'setView')
- AC-7.6 [quality]: test crashed: page.evaluate: TypeError: Cannot read properties of undefined (reading 'setView')
- AC-7.7 [dom]: test crashed: page.evaluate: TypeError: Cannot read properties of undefined (reading 'setView')

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
