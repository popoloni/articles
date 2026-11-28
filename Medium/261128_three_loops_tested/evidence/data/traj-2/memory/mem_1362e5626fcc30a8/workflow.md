# Workflow that worked

Verifier history: M14 129/129, M15 136/136, M16 142/142 (after one HUD markup fix),
M17 147/147 on the first attempt (42 turns, $0.037; the sim already had most of the chain logic).

- Read SPEC.md one section at a time (~73 KB). Relevant ranges: section 14 (endless, ~line 700+),
  14.6 chains (~line 756), section 6 (test hook contract, `freezeDrones`), and the criteria for the current
  milestone. Do not edit SPEC.md. Before editing, grep the spec for the exact words of a failing criterion
  (for example "asleep", "hud-chain", "announces") and read the rule text.
- Before writing new code, grep for the feature's words in `js/`. In M17 the chain and overflow logic was
  already present and only the announcement was missing, so a small hook was enough.
- Start from the verifier's failing line, and find the element or function it names. Reproduce it in a
  scratch script (outside the project directory) before touching the code.
- Cheapest passes so far: M16 attempt 3 (15 turns, $0.010) and M17 (42 turns, $0.037, all checks green).
  Both were minimal edits. M16 attempt 1 (30 turns, $0.117) rewrote whole files and was worse.
- Grep `endless|glitch|ensureChunks|tickOnce|debug|freezeDrones` in `js/sim.js` to find ranges. Grep
  `drones|tiles|hud` in `render.js`, `view3d.js`, `main.js` and `index.html` before changing state shape or ids.
  For a new sim-to-page event, grep `hooks\.` and `onTick|onPhase` to find the wiring.
- Verification pattern:
  1. Node script in the scratch directory loads `sim.js` and checks each criterion, plus classic regressions.
     Run `node <file>` and filter for non-PASS lines. If a check fails, confirm the sim against the spec first.
     Start test games in `playing` (reset with `phase:'playing'`) instead of waiting out the 120-tick `ready`.
  2. `node --check js/sim.js` (and `main.js` / `render.js` / `view3d.js` if edited).
  3. Extract TEMPLATES (from `var TEMPLATES = {` to the closing `};`). Check each is 27 wide with walls at both
     edges, and that `ensureChunks` matches the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none
     (the SVG namespace string is the only allowed `http://`).
  5. Browser smoke test on `file://` with `?test=1` (Playwright: `require('playwright')` resolves from the
     project directory): no page errors, `SparkRun.endless.tileAt` works, HUD hidden in classic and shown in
     endless. For an announcement, read `#announcer` text after the event.
- After any fix, re-run the full check list, not only the failing case. M15 attempt 2 and M16 attempt 2 each
  reported a targeted fix as done without the full list.
- Tool friction: chained Bash commands (`a && b`, `;`-joined greps, `echo "exit $?"`, `$(npm root -g)` prefixes,
  heredocs with quotes) were flagged for approval in M16 and M17. Use one operation per Bash call and write
  scripts with the Write tool. Keep scripts out of the project directory.
