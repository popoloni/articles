# Workflow that worked

Verifier history: M14 129/129, M15 136/136, M16 142/142 (after one HUD markup fix).

- Read SPEC.md one section at a time (~73 KB). Relevant ranges: section 14 (endless), section 6 (test hook
  contract, `freezeDrones`), and the criteria for the current milestone (M16 near line 576). Do not edit
  SPEC.md. Before editing, grep the spec for the exact words of a failing criterion (for example "asleep" or
  "hud-chain") and read the rule text.
- Start from the verifier's failing line, and find the element or function it names. Reproduce it in a
  scratchpad script before touching the code.
- Cheapest pass so far (M16 attempt 3, 15 turns, $0.010): grep the failing criterion id, read the spec
  sentence, compare it with the markup, make a minimal edit, run a short browser script, `node --check`.
  Compare with M16 attempt 1 (30 turns, $0.117), which rewrote whole files.
- Grep `endless|glitch|ensureChunks|tickOnce|debug|freezeDrones` in `js/sim.js` to find ranges. Grep
  `drones|tiles|hud` in `render.js`, `view3d.js`, `main.js` and `index.html` before changing state shape or ids.
- Verification pattern:
  1. Node script in the scratchpad loads `sim.js` and checks each criterion, plus classic regressions.
     Run `node <file>` and filter for non-PASS lines. If a check fails, confirm the sim against the spec first.
  2. `node --check js/sim.js` (and `main.js` / `render.js` / `view3d.js` if edited).
  3. Extract TEMPLATES (from `var TEMPLATES = {` to the closing `};`). Check each is 27 wide with walls at both
     edges, and that `ensureChunks` matches the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none.
  5. Browser smoke test on `file://` with `?test=1` (Playwright: `require('playwright')` works from the project
     directory): no page errors, `SparkRun.endless.tileAt` works, HUD hidden in classic and shown in endless.
- After any fix, re-run the full check list, not only the failing case. M15 attempt 2 and M16 attempt 2 each
  reported a targeted fix as done without the full list.
- Tool friction: chained Bash commands (`sed -i ... && node ...`, `;`-joined greps, heredocs with quotes) were
  flagged for approval in M16 attempts 1 and 2. Use one operation per Bash call and write scripts with the
  Write tool. Keep scripts in the scratchpad, not the project directory.
