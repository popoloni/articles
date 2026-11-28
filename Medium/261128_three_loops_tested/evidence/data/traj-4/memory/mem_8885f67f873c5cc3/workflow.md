# Workflow that worked

- **Start with the verdict.** Fix only what it names. M14 attempt 2 took 16 turns by changing one line.
- **Attempt-1 passes:** M17 147/147, M18 154/154 (36 turns), M19 160/160 (43 turns), M20 165/165 (23 turns). Groundwork often exists; grep for the missing logic first.
- **Verification-only milestones (M20):** one harness per criterion. No game-file edits were needed.
- **Check partial work:** `grep -n "glitch\|endless\|debug\|drone\|hud\|chain\|power\|pickup" js/sim.js js/main.js index.html`. For endless shell, also grep `bestDistance|distance|OVERFLOW|announce`.
- **Fix the harness before the sim.** Most failures were harness errors (see pitfalls). Confirm with `getState()` before blaming the sim.
- **Re-read after scripted edits.** A string-replace patch left a stray fragment in a test file (M19).
- **Harness shape.** Node: `vm` with `window: {}`, then `window.SparkSim.create()`. Page: file:// in headless Chromium (Playwright), read `SparkRun.debug`. Scratch scripts go in the scratchpad.
- **Tool limits.** Compound bash, `sed -i`, heredocs and `for f in ...` loops with `$f` needed approval or were refused. Writes outside the scratchpad were denied (M20). Use Edit, Write and Grep. `node --check a.js && node --check b.js` with names listed ran fine.
- **Re-test classic after shared changes** (movement, drones, renderers, HUD, overlay). M19's overlay cache change meant earlier suites needed re-running.
