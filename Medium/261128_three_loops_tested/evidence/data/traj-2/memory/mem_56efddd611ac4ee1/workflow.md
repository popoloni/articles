# Workflow for the next milestones (M13: 3 attempts; M14: 23 turns, first try; M15: 33 turns, first try)

## Start of a milestone
1. Read the milestone's section of SPEC.md and its acceptance criteria (section 11) before editing. Do not rewrite code first (M13 attempt 1 did, at 38 turns; the 25-turn attempt read first).
2. Grep first for the names the milestone uses (e.g. `glitch`, `endless`, `gameMode`, `debug`, `drone`). Groundwork may already exist: M14 found the glitch already in `sim.js`, so no game file needed changes.
3. Check the hook wiring in `js/main.js` for every `debug` and `window.SparkRun` function the criteria use.

## Making the change
- Add rule tables at module level in `sim.js` next to the existing endless constants, then add spawn, tick and state-output code in that order. Run `node --check js/sim.js` after the edits, before testing (M15 did this).
- Keep rendering out of sim milestones: new names in `drawDrone` must not throw; drawing them is a later milestone.

## Verifying a milestone
- Write a node harness that loads the real `js/endless.js` and `js/sim.js` (via `vm` with a stub `window`/`localStorage`), then check each criterion. This is faster than the browser for sim-only milestones.
- Add a soak run: random input over several endless seeds, checking invariants (positions on walkable live tiles) and no exceptions.
- Trace per tick before changing code when a value is unexpected (see pitfalls.md #3).
- For rendering or hook-surface changes, use the browser with page-error capture.

## Before declaring done
- Run `node --check` on every `js/*.js` file.
- Grep for `Math.random`, `eval(`, `new Function`, and `https?://` in index.html, css and js. The game must be deterministic and self-contained.
- Run a browser check per acceptance criterion, with page-error capture, when the milestone touches anything the browser loads. Confirm zero errors.
- Smoke-test classic and a few random endless runs to confirm nothing throws.
- Check classic regressions when a change touches shared code (`reset`, `step`, `tileAt`, `refreshDerived`, `getState`). M15 checked classic drone count after `clearDrones` (4) and `gameMode` values.
- Check determinism with fresh browser state.
- Recheck the verifier's failure list against your criteria list. Any criterion that crashes must be fixed, not explained away.

## Tooling notes
- Compound shell commands (heredocs, quoted `&&` chains, variables) were blocked for approval in M14. Write scripts with the file tools and keep Bash to simple commands.
- Put scratch scripts in the session scratchpad, not in the project.
