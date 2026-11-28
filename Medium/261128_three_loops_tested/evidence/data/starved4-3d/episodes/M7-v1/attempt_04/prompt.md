You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

STRATEGY: REPAIR. Previous attempts on milestone M7 — 3D shell stopped making progress. Do not rewrite or refactor working code. Work only on the failing criteria listed below, one at a time:
1. Re-read the relevant part of SPEC.md.
2. Reproduce the failure with a small node + Playwright script against index.html?test=1 using window.SparkRun (debug functions and step()).
3. Find the root cause in the code and fix it.
4. Re-run your reproduction, then move to the next criterion.

Diagnosis from the controller: failures concentrate in the classes dom, hook-contract, input.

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
