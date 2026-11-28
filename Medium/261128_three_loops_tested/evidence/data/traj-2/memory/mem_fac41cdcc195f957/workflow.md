# Workflow that worked

- Read SPEC.md one section at a time (~73 KB). Relevant ranges: section 14 (endless), section 6
  (test hook contract, `freezeDrones` near line 145), and the criteria for the current milestone
  (M15 near line 559). Do not edit SPEC.md. Before editing, grep the spec for the exact words of a
  failing criterion (for example "asleep") and read the rule text.
- Start from the verifier's failing line. Reproduce it in a scratchpad node script before touching
  `sim.js`. M15 attempt 2 fixed the failure in 17 turns ($0.011). Attempt 1 took 31 turns ($0.126) and
  spent most of them on a broad rewrite.
- Grep `endless|glitch|ensureChunks|tickOnce|debug|freezeDrones` in `js/sim.js` to find ranges. Grep
  `drones|tiles` in `render.js` and `view3d.js` before changing state shape.
- Verification pattern (M14 passed 129/129, M15 136/136):
  1. Node script in the scratchpad loads `sim.js` and checks each criterion, plus classic regressions.
     Run `node <file>` and filter for non-PASS lines. If a check fails, confirm the sim against the
     spec before changing the sim.
  2. `node --check js/sim.js`.
  3. Extract TEMPLATES (from `var TEMPLATES = {` to the closing `};`). Check each is 27 wide with walls
     at both edges, and that `ensureChunks` matches the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none.
  5. Playwright smoke test on `file://` with `?test=1`: no page errors, `SparkRun.endless.tileAt` works.
- After any fix, re-run the full check list, not only the failing case. Attempt 2 ran only its targeted
  script before reporting, and the verifier still passed.
- Tool friction: shell heredocs containing quotes inside braces were blocked ("expansion obfuscation").
  Write scripts with the Write tool, then run `node <file>`. `cd <dir> && node <file>` works.
  Keep scripts in the scratchpad, not the project directory.
