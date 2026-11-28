# Workflow for implementing SPARK RUN milestones

## Start
1. Read SPEC.md in full, at least the sections for the current milestone and section 14 for endless work. The spec is long (~73 KB), so read it in chunks.
2. Read `js/sim.js` and `js/main.js` before editing. Existing endless code may already be present; attempt 2 found most of M13 already done and needed only one hook.
3. Grep for the milestone's identifiers (`endless`, `gameMode`, `debug`) to see what exists before writing new code.

## Editing
- Keep the sim free of DOM and wall-clock use. Changes to `sim.js` reach the page through `main.js`.
- Add new test hooks to `sim.debug` in `sim.js`. `main.js` exposes them, so no extra wiring is needed there.
- Template and maze data must be exact width (27 columns). Verify with a short node check that parses the `TEMPLATES` and `MAZE` literals.

## Shell and tooling limits seen in these sessions
- Bash heredocs containing braces plus quotes were rejected. Write helper scripts with the file-write tool and run them with `node`.
- `cd` out of the working directory is blocked. Run commands from the working directory with absolute paths.
- `sed -i` on scratch files was rejected. Use the edit tool for small text changes.
- Keep scratch scripts in the session scratchpad, not in the project.

## Verification before finishing
- Run the node harness covering the milestone's acceptance criteria. Also run a classic-game regression sample (AC-2.x and similar) to catch breakage.
- Run a headless browser check for page errors and console errors. Confirm the hook names the verifier uses exist and are callable.
- Grep `js/` for `Math.random`, `eval(`, `new Function`, and `https?://`. None should appear.
- Report what you ran and what failed. Do not claim acceptance; the independent verifier decides it.
