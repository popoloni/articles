# Workflow for the next milestones
(M13: 3 attempts; M14: 23 turns, first try; M15: 33 turns, first try; M16: 31 turns, first try; M17: 34 turns, first try; M18: 46 turns, first try, 154/154)

## Start
1. Read the milestone's SPEC.md section and its section 11 criteria before editing. M13 attempt 1 rewrote code first (38 turns) and was slower than the attempt that read first (25 turns).
2. Grep for the milestone's names, HUD ids and hook names, and check colour tables for the new types. M14 found glitch logic already in `sim.js`; M16 found missing HUD ids and classic-only colours; M17 found chain logic already present, with only the overflow path and announcer missing; M18 found the loadout/pickup groundwork present, with the endless tick path missing.
3. Check `js/main.js` wiring for every `debug` and `SparkRun` function the criteria use, and for every sim hook the criteria need.
4. For each "announce/show/display" criterion, trace the path from the sim event to the DOM. Events alone do nothing in the UI.

## Making the change
- Sim milestones: module-level rule tables in `sim.js` next to the endless constants, then spawn, tick and state output. Run `node --check` before testing.
- Hooks: add the callback to the `hooks` object in `sim.js`, call it at the event, and pass it from `main.js`. Keep the sim free of DOM access.
- Render milestones: rewriting `render.js` and `view3d.js` whole worked in M16. Then small edits to `index.html` and `main.js`.
- New names must not throw in rendering. Use a default colour for unknown types.
- Timers: count only in `playing` ticks, and decide the order of pickup, effect and countdown within the tick explicitly.

## Verifying
- Sim: a node `vm` harness that loads the real `endless.js` and `sim.js` with stub `window`/`localStorage`, one check per criterion. Add a soak with random input over several seeds (positions on live tiles, zero exceptions).
- Harness setup: `reset({mode:'endless', seed, phase:'playing'})`. Use full drone type names with `spawnDrone`.
- Make checks match the code. M17 had one over-strict check (chain 2 after 20 ticks was correct because Spark kept eating bits). M18's first run had 5 failures, all wrong expectations, then 50/50 after correction. Read the code before judging a failure.
- Render or hooks: Playwright (`require('playwright')` worked in M16 to M18) from `file://` with page-error capture, per criterion. Read `#announcer` textContent and the HUD ids.
- On a failing check, diagnose with a small script that prints the failing cells before changing code.

## Before done
- `node --check` every `js/*.js` file.
- Grep `js/`, `css/` and `index.html` for `Math.random`, `eval(`, `new Function`, `https?://`. The only allowed URL is `http://www.w3.org/2000/svg`.
- Smoke-test classic and endless runs; check classic drone count (4) when shared code changes.
- Fix every failure on the verifier's list. Do not explain them away.

## Tooling
- Compound shell commands were blocked for approval (M14, M16, M17). A `cd ... && ...` chain was rejected in M17, as were `$VAR` expansions. Use Grep, Read and Write; keep each Bash call to one simple command.
- Write harness and browser scripts with Write into the scratchpad from the environment, not the project. Run them with a single `node <path>` call.
- Tool names are case-sensitive (M18 called a mistyped MCP name once).
