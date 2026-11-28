# Workflow that worked

- **Read the current workspace first.** M13 attempt 2 found the engine already present, added the one missing hook, and passed 123/123 in 18 turns ($0.094). Attempt 1 took 43 turns ($0.485) and passed 120/123. M17 also found most of the logic present (chain, bit values, `chainBroken`) and only built the missing overflow path.
- **Use the verifier's failure lines as the checklist.** Each gives the criterion ID, category and error. Fix those first, then re-run.
- **Never close a failing criterion with "cannot reproduce, no change".** M14 attempt 2 did this and failed again. Re-read the spec formula and the verifier's numbers, match the spec's literal wording, re-check.
- **Keep shell commands simple.** Compound commands (`&&`, `|`, `;`), `sed -i` chained with `node`, heredocs, and braces next to quotes were rejected or needed approval (M14, M15, M17: `sed ... | grep -v` needed approval). Write scripts with the Write tool, run `node <file>` alone, and make small script edits with Edit.
- **Playwright:** `require('playwright')` by global name worked (a local `node_modules` path does not exist). Use `file://` with `?test=1`.
- **Node harness:** load `js/endless.js` then `js/sim.js` into a `vm` context with `window = {}`, then call the exposed hooks.
- **Phases:** title, then ready (120 ticks), then playing.
- **Per-tick repro:** measure per-tick deltas, not only totals (this exposed the M14 catch-up exit).
- **Derive data by script** from SPEC.md, then compare character by character.
- **Broader classic check at the end.** M15 ran a classic soak and smoke check, which passed. M17 did the same. Keep doing this.
- **Endless soak:** several seeds, thousands of ticks, glitch frozen (M15: six seeds, 3,000 ticks each).
- **Results so far:** M13 — 120/123, then 123/123. M14 — 128/129, 128/129, then 129/129. M15 — 136/136 on attempt 1 (39 turns, 270 s, $0.159). M17 — 147/147 on attempt 1 (24 turns, 94 s, $0.027). Sessions cover M13–M15 and M17 (no M16 session). Milestones after M17 are untested.
