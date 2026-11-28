# Workflow that reached 123/123 with fewer turns

## Start of a milestone
1. Read the milestone's section of SPEC.md and its acceptance criteria (section 11) before editing. Attempt 2 (25 turns) did this; attempt 1 (38 turns) rewrote code first.
2. Read the existing modules that the milestone touches (`js/endless.js`, `js/sim.js`, `js/main.js`). Grep first for names the milestone uses (e.g. `endless`, `gameMode`, `debug`). Groundwork may already exist.
3. Check the hook wiring in `js/main.js` for every `debug` and `window.SparkRun` function the criteria use.

## Before declaring done
- Run `node --check` on every `js/*.js` file.
- Grep for `Math.random`, `eval(`, `new Function`, and `https?://` in index.html, css and js. The game must be deterministic and self-contained.
- Run a browser check per acceptance criterion, with page-error capture. Confirm zero errors.
- Check classic regressions when a change touches shared code (`reset`, `step`, `tileAt`).
- Check determinism with fresh browser state.
- Recheck the verifier's failure list against your criteria list. Any criterion that crashes must be fixed, not explained away.

## Tooling notes
- Compound shell commands (heredocs, `&&` chains with quoting, variables) were blocked for approval. Use the file Write/Edit tools for scripts, and keep Bash calls to single simple commands.
- Keep a single `node --check` call short; a compound loop with a variable was also blocked.
