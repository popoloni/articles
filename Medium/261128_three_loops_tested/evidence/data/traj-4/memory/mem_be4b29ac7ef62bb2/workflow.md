# Workflow that worked

Reading the spec:
- SPEC.md is large (about 73 KB). Do not `cat` it whole. Run `grep -n '^#'` for the headings, then `sed -n` only the sections the milestone needs (for M13: sections 3 and 14, plus the acceptance criteria for AC-13.x and AC-20.4; for M14: section 14 and the M14 block of AC-14.x).
- Acceptance criteria are tagged `AC-n.m [category]`. Map each one to the code it touches before editing.
- Note exactly which field each AC checks (e.g. `getState().glitchSpeed`) and whether it is the base or the effective value.

Editing:
- Prefer targeted edits to sim.js. Keep the classic path unchanged and guard new logic with `gameMode === 'endless'`.
- Put new static data (templates, PRNG) in its own js file and load it from index.html.
- Keep the M14 glitch logic in `endlessTick()`; change it there, not in main.js.

Self-checks (these caught real problems):
- Node check that loads the real js files with a stub `window` (via `vm` or `eval`). Load `window.SparkSim.create` (sim.js) for sim-level checks; `window.SparkRun` only exists in the page shell. Check template shape and the M13/M14 state fields. Diff classic-after-endless against fresh classic.
- Start probes in `playing`: `reset({mode:'endless', seed:1, phase:'playing'})`. A reset in the default `ready` phase does not move the glitch or Spark, so a 60-tick check reads zero.
- Stress run: 20,000 ticks in each mode, no exceptions, plus timing for `step(3600)` (about 9 ms).
- Headless browser check from file:// (Playwright loads from the global npm install). Confirm no console errors, the hook state, and endless behaviour after about 130 ticks.
- Static greps: no `https?://` outside the SVG namespace, no `Math.random`, no `eval`/`new Function`.
- Run the full verifier-style check of every AC in the milestone before reporting done; a partial harness can pass while a single AC fails (M14 attempt 1 did this).

Tooling notes:
- Shell heredocs containing quotes and braces were rejected. Write scripts with the Write tool into the scratchpad directory, then run them with a simple `node <file>` command.
- Compound bash commands (several operations joined with `&&`, `;` or pipes, or any `cd`) can trigger approval. Keep bash calls to one simple operation, and use absolute paths.
- Keep test scripts out of the project directory.

Cost/turns (for reference):
- M14 attempt 2: 24 turns, about $0.014, passed 129/129 after a one-line fix.
- M14 attempt 1: 14 turns, about $0.020, passed 128/129; much of its time went to harness mistakes.
- M13 attempt 2 finished in 35 turns with about $0.04 of cost; attempt 1 spent more time reading whole files and debugging the parser.
