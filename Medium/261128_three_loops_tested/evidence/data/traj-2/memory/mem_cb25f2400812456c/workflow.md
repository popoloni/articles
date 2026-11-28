# Workflow that worked

- Read SPEC.md section by section, not all at once. The spec is ~73 KB. Use the offset/limit
  reads on the relevant section (for example section 14 for endless mode, 11 for the acceptance
  criteria). Do not edit SPEC.md.
- Read `js/sim.js` in full before editing. Grep `drones|tiles|glide|maze` in `view3d.js` and
  `render.js` before changing state shape.
- Verify with a node script that loads `sim.js` directly. Extract TEMPLATES by slicing from
  `var TEMPLATES = {` to the closing `};`. Check every template is 27 wide with walls at both edges,
  and check that `ensureChunks` matches the spec sequence. Then run a Playwright check against
  `file://` with `?test=1` for page errors and the `SparkRun.endless.tileAt` hook.
- Self-check the deliverable with Grep: no `Math.random`, `eval(`, `new Function`, or external
  `http(s)://` URLs in `js/`, `index.html`, or `css/`.
- Tool friction seen in both sessions: compound Bash commands with `cd`, heredocs with quotes
  inside braces, and `sed -i` were repeatedly blocked for approval. Write scripts with the Write
  tool into the scratchpad, run them with a plain `node <file>`, and use the Grep tool instead of
  `grep` in Bash.
- Keep test scripts out of the project directory. Put them in the scratchpad.
