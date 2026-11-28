You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M12 — Performance and soak. Make every acceptance criterion of M12 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M12.

Acceptance criteria of M12 (from SPEC.md section 11):
- **AC-12.1** [quality] `render()` takes on average under 60 ms at a 1000×1075 backing store (20 draws, headless Chromium).
- **AC-12.2** [quality] `step(3600)` in `3d` view completes in under 1.5 s.
- **AC-12.3** [quality] 20,000 ticks of random input and random view/camera switching across several levels raise no errors, and the invariants of N4 hold.
- **AC-12.4** [timing] Determinism: the same seed and inputs give identical `getState()` **and** identical `getCamera()` in every camera mode.
- **AC-12.5** [quality] `js/*.js` contain no `Math.random`, no `eval`/`new Function`, and no `http://`/`https://` URLs (A3); the page makes no requests other than `file:`, `data:`, `blob:`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
