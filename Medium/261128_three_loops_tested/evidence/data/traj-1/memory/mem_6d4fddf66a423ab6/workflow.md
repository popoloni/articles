# Workflow that worked

- Read the spec's milestone section and the acceptance criteria first, then the existing `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep for the milestone's keywords (`endless`, `debug`, `gameMode`) before writing code; partial work may already exist.
- Smallest fix first: attempt 2 read the failing verifier message, found the missing hook, added it, and verified. It used 22 turns and $0.135, versus 49 turns and $0.387 for attempt 1, which rewrote a large amount of code.
- Verify with headless Chromium (Playwright, `require('playwright')` works) in test mode (`?test=1`). Check for page errors. Cover every criterion of the milestone plus a few classic regressions.
- Static self-checks before finishing: grep for `Math.random` (gameplay randomness must be seeded), `http(s)://` outside the SVG namespace (no network), and stray files in `js/` or `css/`.
- Keep scratch scripts and test output in the session scratchpad, never in the project folder.
- Bash guard: compound commands (`cd && ...`, `mktemp`, `sed -i`, multi-step `&&` chains) and brace-with-quote expansions get blocked. Use the Edit/Write tools for file changes and run one simple command at a time.
- Verifier results are the acceptance signal; report them faithfully, including any failing checks.
