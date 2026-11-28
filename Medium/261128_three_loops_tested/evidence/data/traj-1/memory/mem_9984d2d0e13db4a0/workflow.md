# Workflow that worked

- Start by reading the milestone's spec section and acceptance criteria, then `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep the milestone keywords (`endless`, `debug`, `gameMode`, `glitch`, `drone`, `chain`, and the milestone's own nouns such as `pickup`, `loadout`, `power`) first; partial work may exist.
- Confirm helper behaviour and exact text before editing. Order that passed: flag plumbing, then the mechanic at its tick-order step, then debug hooks, then HUD/render. Add each hook the ACs name in the same pass as its mechanic.
- Smallest fix first: adding a single missing hook after reading the verifier message took 15 turns, $0.018 (M16 attempt 2) and 22 turns, $0.135 (M13 attempt 2). A full rewrite took 49 turns, $0.387 (M13 attempt 1).
- Results on first attempt: M14 25 turns, verifier 129/129. M15 31 turns, $0.095, verifier 136/136. M18 32 turns, 247 s, $0.150, verifier 154/154, using targeted Edits on `sim.js` only.
- Test pattern that passed: one harness file with one PASS line per AC plus classic and endless regressions. Load `endless-data.js` before `sim.js` in a Node `vm` context, create the sim via `SparkSim.create`, and print spawned entities before asserting. Grep out PASS lines to read failures.
- Verify with headless Chromium (Playwright via `require('playwright')`) in `?test=1` mode. Check for page errors (M18 smoke run: `errors: []`). Keep a small regression smoke test (classic reset/step, glitch, endless generation, classic HUD hidden) in the scratchpad.
- Static self-checks before finishing: grep `Math.random` (must be seeded), `http(s)://` outside the SVG namespace, and stray files in `js/` and `css/`. Run `node --check` on each edited JS file.
- Keep scratch files in the scratchpad path given in the environment, never in the project. A Write to a different directory was refused in M18.
- Shell guard: heredocs containing a brace next to a quote, `cd … && … > file` compounds, and a Bash call that chains `grep` with `sed` were blocked (M16, M18). Write scripts with the Write tool, run one simple command at a time, and use Edit for changes and Grep/Read for searches. Chains of `node --check` passed.
- Verifier results are the acceptance signal. An agent's own Playwright or harness pass is not acceptance until the verifier runs; report failures faithfully and say when the verifier has not run.
