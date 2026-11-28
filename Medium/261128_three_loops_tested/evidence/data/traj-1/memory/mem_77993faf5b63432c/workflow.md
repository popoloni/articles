# Workflow that worked

- Start by reading the milestone's spec section and acceptance criteria, then `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep the milestone keywords (`endless`, `debug`, `gameMode`, `glitch`, `drone`) first; partial work may exist.
- Confirm helper behaviour and exact text before editing. Order that passed: flag plumbing, then the mechanic at its tick-order step, then debug hooks.
- Smallest fix first: reading the verifier message and adding the missing hook (M13 attempt 2) took 22 turns and $0.135; the rewrite in attempt 1 took 49 turns and $0.387.
- Results on first attempt: M14 25 turns, verifier 129/129. M15 31 turns, $0.095, verifier 136/136. Both used one Playwright test file with one assertion per AC plus classic regressions, and a probe script to print spawned entities before asserting.
- Verify with headless Chromium (Playwright via `require('playwright')`) in `?test=1` mode. Check for page errors. Keep a small regression smoke test (classic reset/step, glitch, endless generation) in the scratchpad, since earlier suites may be unavailable.
- Static self-checks before finishing: grep `Math.random` (must be seeded), `http(s)://` outside the SVG namespace, and stray files in `js/` and `css/`. `node --check js/sim.js` after edits.
- Keep scratch files in the scratchpad, never in the project.
- Shell guard: chained commands (`cd && ...`, `a; b`), `sed -i`, and brace-with-quote expansions get blocked. Use Edit/Write for changes, the Grep tool for searches, and one simple command at a time.
- Verifier results are the acceptance signal. An agent's own Playwright pass is not acceptance until the verifier runs; report failures faithfully.
