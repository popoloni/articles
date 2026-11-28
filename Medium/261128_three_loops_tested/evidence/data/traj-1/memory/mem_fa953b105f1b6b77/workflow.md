# Workflow that worked

- Read the spec's milestone section and the acceptance criteria first, then the existing `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep for the milestone's keywords (`endless`, `debug`, `gameMode`, `glitch`) before writing code; partial work may already exist.
- Read the exact code ranges you will touch and confirm helper behaviour (e.g. `endOverload` exists, `mazeWalkable(null)` is false) before editing.
- Order of edits that passed: flag plumbing (defaults and `setFlags`) first, then the mechanic at its tick-order step, then debug hooks for the tests.
- Smallest fix first: attempt 2 of M13 read the failing verifier message, found the missing hook, added it, and verified. It used 22 turns and $0.135, versus 49 turns and $0.387 for attempt 1, which rewrote a large amount of code.
- M14 attempt 1: 25 turns, 110 s, $0.031, verifier 129/129 on the first try. The agent wrote a Playwright check with one assertion per AC plus classic regressions; two of its own failures were harness mistakes (see pitfalls), and it fixed the test rather than the game.
- Verify with headless Chromium (Playwright, `require('playwright')` works) in test mode (`?test=1`). Check for page errors. Cover every criterion of the milestone plus a few classic regressions.
- Static self-checks before finishing: grep for `Math.random` (gameplay randomness must be seeded), `http(s)://` outside the SVG namespace (no network), and stray files in `js/` or `css/` (listing the folders is enough).
- Keep scratch scripts and test output in the session scratchpad, never in the project folder.
- Bash guard: compound commands (`cd && ...`, `mktemp`, `sed -i`, multi-step `&&` chains) and brace-with-quote expansions can get blocked. Prefer Edit/Write for file changes and run one simple command at a time.
- Verifier results are the acceptance signal; report them faithfully, including any failing checks. An agent's own Playwright pass is not acceptance until the verifier runs.
