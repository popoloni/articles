You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M17 — Chains and the overflow. Make every acceptance criterion of M17 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M17.

Acceptance criteria of M17 (from SPEC.md section 11):
- **AC-17.1** [scoring] `chain` counts bits; bit values are 10, 20, 30 and 40 by chain band, as in 14.6.
- **AC-17.2** [scoring] Entering an empty tile breaks the chain (`chainBroken` with its length); cores and pickups neither add to nor break it.
- **AC-17.3** [scoring] Reaching 256 triggers the overflow: every drone destroyed for +100 each, `overflows` +1, chain back to 0, event `overflow`.
- **AC-17.4** [scoring] `bestChain` keeps the longest chain of the game; a new game starts with `chain` and `bestChain` 0.
- **AC-17.5** [a11y] `#announcer` says `Overflow`, and `#hud-chain` follows `chain`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.
