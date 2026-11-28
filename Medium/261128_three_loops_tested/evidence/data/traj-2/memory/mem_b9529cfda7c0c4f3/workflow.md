# Workflow for the next milestones (M13 took 3 attempts; M14 passed in 23 turns)

## Start of a milestone
1. Read the milestone's section of SPEC.md and its acceptance criteria (section 11) before editing. Do not rewrite code first (M13 attempt 1 did, at 38 turns; the 25-turn attempt read first).
2. Grep first for the names the milestone uses (e.g. `glitch`, `endless`, `gameMode`, `debug`). Groundwork may already exist: in M14 the sim already implemented the glitch, so no game file needed changes.
3. Check the hook wiring in `js/main.js` for every `debug` and `window.SparkRun` function the criteria use.

## Verifying a milestone
- Write a node harness that loads the real `js/endless.js` and `js/sim.js` (via `vm` with a stub `window`/`localStorage`), then check each criterion. This is faster than the browser for sim-only milestones.
- If a value is unexpected, trace it per tick before changing code. In M14 the trace showed the game was right and the test geometry was wrong.
- For rendering milestones, use the browser with page-error capture.

## Before declaring done
- Run `node --check` on every `js/*.js` file.
- Grep for `Math.random`, `eval(`, `new Function`, and `https?://` in index.html, css and js. The game must be deterministic and self-contained.
- Run a browser check per acceptance criterion, with page-error capture. Confirm zero errors.
- Smoke-test classic and a few random endless runs to confirm nothing throws (M14 did this).
- Check classic regressions when a change touches shared code (`reset`, `step`, `tileAt`).
- Check determinism with fresh browser state.
- Recheck the verifier's failure list against your criteria list. Any criterion that crashes must be fixed, not explained away.

## Tooling notes
- Compound shell commands (heredocs, `&&` chains with quoting, variables) were blocked for approval. Use the file Write/Edit tools for scripts, and keep Bash calls to single simple commands.
- Keep a single `node --check` call short; a compound loop with a variable was also blocked.
- Put scratch scripts in the session scratchpad, not in the project.
