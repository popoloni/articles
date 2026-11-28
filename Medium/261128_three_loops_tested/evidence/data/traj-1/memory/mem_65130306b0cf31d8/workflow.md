# Workflow that worked

- **Read the current workspace first.** M13 attempt 2 found the engine already present, added the one missing hook, and passed 123/123 in 18 turns ($0.094). Attempt 1 took 43 turns ($0.485) and passed 120/123.
- **Use the verifier's failure lines as the checklist.** Each gives the criterion ID, category and error. Fix those first, then re-run.
- **Never close a failing criterion with "cannot reproduce, no change".** M14 attempt 2 did this and failed again. Re-read the spec formula and the verifier's numbers, match the spec's literal wording, re-check.
- **Keep shell commands simple.** Compound commands (`&&`, `|`, `;`), `sed -i` chained with `node`, heredocs, and braces next to quotes were rejected or needed approval (M14, M15). Write scripts with the Write tool, run `node <file>` alone, and make small script edits with Edit.
- **Playwright:** `require('playwright')` by global name worked (a local `node_modules` path does not exist). Use `file://` with `?test=1`.
- **Node harness:** load `js/endless.js` then `js/sim.js` into a `vm` context with `window = {}`, then call the exposed hooks.
- **Phases:** title, then ready (120 ticks), then playing.
- **Per-tick repro:** measure per-tick deltas, not only totals (this exposed the M14 catch-up exit).
- **Derive data by script** from SPEC.md, then compare character by character.
- **Broader classic check at the end.** M15 ran a classic soak and smoke check, which passed. Keep doing this.
- **Endless soak:** several seeds, thousands of ticks, glitch frozen (M15: six seeds, 3,000 ticks each).
- **Results so far:** M13 — 120/123, then 123/123. M14 — 128/129, 128/129, then 129/129. M15 — 136/136 on attempt 1 (39 turns, 270 s, $0.159). Sessions cover M13–M15. Later milestones are untested.
