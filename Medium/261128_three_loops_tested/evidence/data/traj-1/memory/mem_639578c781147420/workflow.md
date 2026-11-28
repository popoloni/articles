# Workflow that worked

- Start by reading the milestone's spec section and acceptance criteria, then `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep the milestone keywords (`endless`, `debug`, `gameMode`, `glitch`, `drone`, `chain`, `overflow`) first; partial work may exist. M17 found chain logic already in place and only the overflow effects missing, so a 21-turn fix was enough.
- Confirm helper behaviour and exact text before editing. Order that passed: flag plumbing, then the mechanic at its tick-order step, then debug hooks, then HUD/render. Wire new sim-to-UI messages through a hook in `SparkSim.create` (main.js).
- Smallest fix first: adding a single missing hook after reading the verifier message took 15 turns, $0.018 (M16 attempt 2) and 22 turns, $0.135 (M13 attempt 2). A full rewrite took 49 turns, $0.387 (M13 attempt 1).
- Results on first attempt: M14 25 turns, verifier 129/129. M15 31 turns, $0.095, verifier 136/136. M17 21 turns, $0.021, verifier 147/147. Each used one Playwright test file with one assertion per AC plus classic regressions, and a probe script to print spawned entities before asserting.
- Verify with headless Chromium (Playwright via `require('playwright')`) in `?test=1` mode. Check for page errors. Keep a small regression smoke test (classic reset/step, glitch, endless generation, classic HUD hidden) in the scratchpad.
- Static self-checks before finishing: grep `Math.random` (must be seeded), `http(s)://` outside the SVG namespace, and stray files in `js/` and `css/`. `node --check js/sim.js js/main.js` after edits.
- Keep scratch files in the scratchpad, never in the project.
- Shell guard (hit in M16 twice and M17 once): heredocs containing a brace next to a quote, and `cd … && … > file` or `cd … && git …` compound commands, get blocked. Write scripts with the Write tool, run one simple command at a time, and use Edit for changes and Grep for searches.
- Verifier results are the acceptance signal. An agent's own Playwright pass is not acceptance until the verifier runs; report failures faithfully and say when the verifier has not run.
