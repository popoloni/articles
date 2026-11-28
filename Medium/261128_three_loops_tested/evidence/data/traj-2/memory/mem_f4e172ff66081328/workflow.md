# Workflow for the next milestones
(Turns: M14 23, M15 33, M16 31, M17 34, M18 46, M19 31, M20 21. First-try passes M14–M20.)

## Start
1. Read the milestone's SPEC.md section and section 11 criteria before editing. Reading first (25 turns) beat rewriting first (38) in M13.
2. Grep for the milestone's names, HUD ids, hook and key names. Groundwork is often already in `sim.js`; the gap is usually the endless tick path, the overflow path, or UI wiring.
3. Check `js/main.js` for every `debug`/`SparkRun` function and sim hook the criteria use.
4. For each announce/show/display/overlay criterion, trace sim event or state to the DOM.
5. Soak/verification-only milestones (M20) may need no code changes. Check each criterion against the existing code before editing.

## Making the change
- Sim: rule tables next to endless constants in `sim.js`, then spawn, tick, state output. `node --check` before testing.
- Hooks: add to `hooks` in `sim.js`, call at the event, pass from `main.js`. No DOM in the sim.
- Shell features: key handling in the `sim.js` title phase; overlays and persistence in `main.js`. No CSS or spec edits were needed in M17–M20.
- Render: rewriting `render.js`/`view3d.js` whole worked (M16). Unknown types get a default colour; never throw.
- Timers count only in `playing` ticks; fix the order of pickup, effect and countdown explicitly.

## Verifying
- Sim: node `vm` harness loading the real `endless.js` and `sim.js` with stub `window`/`localStorage`; one check per criterion; soak over several seeds.
- Soak (M20): random input dies by glitch contact around tick 500. For 20,000-tick runs, hold the glitch still (`freezeGlitch`) and bias input north so Spark stays ahead of it. Check invariants every tick (live walkable tiles, top row above player, discarded rows `null`, score never decreasing).
- Determinism (M20): compare states tick by tick with the same seed and inputs. Strip `highScore` and `events` before comparing; `highScore` is persisted by design.
- Setup: `reset({mode:'endless', seed, phase:'playing'})`; full drone type names.
- Read the code before judging a failure: M17 had one over-strict check; M18 had five wrong expectations.
- Browser: Playwright (`require('playwright')`) from `file://`, page-error capture, per criterion. Read `#announcer`, HUD ids, overlay text. Time `SparkRun.view3d.render()` over many frames and `SparkRun.step(3600)`; both were far under AC-20.3 budgets in M20.
- On failure, print failing cells or state with a small script before changing code.

## Before done
- `node --check` every `js/*.js`.
- Grep `js/`, `css/`, `index.html` for `Math.random`, `eval(`, `new Function`, `https?://`. Only `http://www.w3.org/2000/svg` is allowed.
- Smoke-test classic and endless; classic drone count (4) when shared code changes.
- Fix every verifier failure; do not explain them away.

## Tooling
- Compound shell commands, `$VAR` expansion and `sed -i` were blocked for approval (M14, M16, M17, M19). Use Grep, Read, Edit and Write; one simple Bash call at a time.
- Write scripts into the scratchpad and run each with one `node <path>` call.
- Wrap long Playwright runs in a `timeout` (M20 used about 170 s).
