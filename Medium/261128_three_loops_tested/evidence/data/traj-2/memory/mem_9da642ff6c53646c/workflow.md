# Workflow that worked

- Read SPEC.md section by section, not all at once. The spec is ~73 KB. Use the offset/limit
  reads on the relevant section (for example section 14 for endless mode, 11 for the acceptance
  criteria). Do not edit SPEC.md.
- Read `js/sim.js` in chunks before editing; Grep for `endless|glitch|ensureChunks|tickOnce|debug`
  first to find the right ranges. Grep `drones|tiles|glide|maze` in `view3d.js` and `render.js`
  before changing state shape.
- Verification pattern that passed M14 on the first attempt (verifier 129/129):
  1. Write a node script in the scratchpad that loads `sim.js` directly and checks each criterion,
     plus a few classic checks for regressions. Run it with `node <file>` and filter the output
     for non-PASS lines. A failed check may be a test-authoring error, so confirm the sim
     behaviour against the spec before changing the sim.
  2. Extract TEMPLATES by slicing from `var TEMPLATES = {` to the closing `};`. Check every
     template is 27 wide with walls at both edges, and check that `ensureChunks` matches the spec
     sequence.
  3. Grep the deliverable for `Math.random`, `eval(`, `new Function`, or `https?://` in `js/`,
     `index.html`, and `css/`. Expect no matches.
  4. Run a Playwright check against `file://` with `?test=1`. Confirm no page errors and that the
     `SparkRun.endless.tileAt` hook works.
- Tool friction: earlier notes say compound Bash commands with `cd`, heredocs with quotes inside
  braces, and `sed -i` were blocked for approval. In M14, `cd <dir> && node <file>` ran fine.
  Prefer the Write and Grep tools, and plain `node <file>` for scripts.
- Keep test scripts out of the project directory. Put them in the scratchpad.
