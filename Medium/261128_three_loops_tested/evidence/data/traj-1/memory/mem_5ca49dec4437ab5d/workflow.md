# Workflow that worked

- **Read the workspace first.** M13 attempt 2 found the engine present, added one hook, passed 123/123 in 18 turns ($0.094). Attempt 1 took 43 turns and passed 120/123. M19 found the endless state already present and needed only shell code.
- **Shell-only milestones are cheap.** M19 changed one `KeyE` branch in `sim.js` and overlay/announcer/storage in `main.js`. It passed 160/160 on attempt 1 (33 turns, $0.038).
- **Use the verifier's failure lines as the checklist.** Fix those, then re-run. Never close a failing criterion with "cannot reproduce, no change" (M14 attempt 2 failed again).
- **Keep shell commands simple.** Compound commands, chained `sed -i`, heredocs and braces next to quotes were rejected or needed approval (M14, M15). Use the Write tool for scripts, run `node <file>` alone, edit with Edit.
- **Playwright:** `require('playwright')` by global name works. Use `file://` with `?test=1`. Keep harness scripts in the scratchpad.
- **Node harness:** load `js/endless.js` then `js/sim.js` in a `vm` context with `window = {}`.
- **Per-tick repro** exposes catch-up exits that totals hide (M14).
- **Derive data by script** from SPEC.md and compare character by character.
- **Endless soak:** several seeds, thousands of ticks, glitch frozen (M15: six seeds × 3,000 ticks).
- **Results:** M13 120/123 then 123/123. M14 128/129, 128/129, then 129/129. M15 136/136 on attempt 1 (39 turns, $0.159). M19 160/160 on attempt 1. Sessions cover M13–M15 and M19 only; M16–M18 and M20 are untested.
