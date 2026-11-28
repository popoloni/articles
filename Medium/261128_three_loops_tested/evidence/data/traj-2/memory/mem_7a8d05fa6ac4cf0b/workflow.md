# Workflow for the next milestones
(M13: 3 attempts; M14: 23 turns, first try; M15: 33 turns, first try; M16: 31 turns, first try)

## Start
1. Read the milestone's SPEC.md section and its section 11 criteria before editing. M13 attempt 1 rewrote code first (38 turns) and was slower than the attempt that read first (25 turns).
2. Grep for the milestone's names and HUD ids, and check colour tables for the new types. M14 found glitch logic already in `sim.js`; M16 found missing HUD ids and classic-only colours.
3. Check `js/main.js` wiring for every `debug` and `SparkRun` function the criteria use.

## Making the change
- Sim milestones: module-level rule tables in `sim.js` next to the endless constants, then spawn, tick and state output. Run `node --check` before testing.
- Render milestones: rewriting `render.js` and `view3d.js` whole worked in M16. Then small edits to `index.html` and `main.js`.
- New names must not throw in rendering. Use a default colour for unknown types.

## Verifying
- Sim: a node `vm` harness that loads the real `endless.js` and `sim.js` with stub `window`/`localStorage`, one check per criterion. Add a soak with random input over several seeds (positions on live tiles, zero exceptions).
- Render or hooks: Playwright (`require('playwright')` worked in M16) with page-error capture, per criterion.
- On a failing check, diagnose with a small script that prints the failing cells before changing code.

## Before done
- `node --check` every `js/*.js` file.
- Grep `js/`, `css/` and `index.html` for `Math.random`, `eval(`, `new Function`, `https?://`. The only allowed URL is `http://www.w3.org/2000/svg`.
- Smoke-test classic and endless runs; check classic drone count (4) when shared code changes.
- Fix every failure on the verifier's list. Do not explain them away.

## Tooling
- Compound shell commands were blocked for approval (M14, M16), as were `$VAR` expansions. Use Grep, Read and Write; keep each Bash call to one simple command.
- Put scratch scripts in the scratchpad from the environment, not the project.
