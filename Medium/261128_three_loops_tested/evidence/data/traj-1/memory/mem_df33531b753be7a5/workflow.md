# Workflow that worked

- Read the milestone's spec section and ACs, then `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep milestone keywords (`endless`, `debug`, `gameMode`, `glitch`, `drone`, `chain`, `power`) first; partial work may exist.
- If the code already meets the ACs, make no edits; verify and report. M20 did this.
- Order that passed: flag plumbing, then the mechanic at its tick-order step, then debug hooks, then HUD/render.
- Smallest fix first: a single missing hook took 15 turns, $0.018 (M16 attempt 2). A full rewrite took 49 turns, $0.387 (M13 attempt 1).
- First-attempt passes: M14 25 turns (129/129); M15 31 turns, $0.095 (136/136); M20 38 turns, $0.044 (165/165).
- Soak pattern (M20): a Node harness stubs `window`, loads `endless-data.js` then `sim.js`, runs about 20k endless ticks, prints PASS/FAIL per AC: no errors, score non-decreasing within a game, `topRow <= player.y − 40`, Spark/drones on walkable live tiles, null discarded rows, determinism, classic-after-endless equal to fresh classic.
- Browser checks: headless Chromium via Playwright (`require('playwright')`) in `?test=1`. Check page errors. Keep one regression smoke test (classic reset/step, glitch, endless generation, classic HUD hidden) in the scratchpad.
- Static self-checks: one Grep over `js/` and `index.html` for `Math.random`, `eval`, `new Function`, `fetch(`, `XMLHttpRequest`, `require(`, `import`, `https?://` (SVG namespace excepted); look for stray files in `js/`, `css/`. Run `node --check js/sim.js` after edits.
- Keep scratch files out of the project directory.
- Shell guard: heredocs with a brace next to a quote, `cd … && …`, and `grep … && grep …` chains were blocked or needed approval (M16, M20). Write scripts with the Write tool, run one simple command at a time (`node file.js 2>&1 | head` worked), and use Edit and Grep.
- Verifier results are the acceptance signal. Agent-side checks are not acceptance until the verifier runs; report failures and say when it has not run.
