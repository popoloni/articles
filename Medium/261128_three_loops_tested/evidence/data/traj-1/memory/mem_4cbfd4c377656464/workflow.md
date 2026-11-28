# Workflow that worked

- **Read the workspace first.** M13 attempt 2 found the engine present, added one hook, passed 123/123 in 18 turns ($0.094); attempt 1 took 43 turns and passed 120/123. M19 needed only shell code. M20 needed no code change.
- **Shell-only milestones are cheap.** M19 changed one `KeyE` branch in `sim.js` and overlay/announcer/storage in `main.js`; 160/160 on attempt 1 (33 turns, $0.038).
- **Use the verifier's failure lines as the checklist.** Fix those, then re-run. Never close a failing criterion with "cannot reproduce, no change" (M14 attempt 2 failed again).
- **Keep shell commands simple.** Compound commands (`cd … && …`, `… | head`), chained `sed -i`, heredocs and braces next to quotes were rejected or needed approval (M14, M15, M20). Use Write for scripts, run `node <file>` alone, edit with Edit.
- **Playwright:** `require('playwright')` by global name works. Use `file://` with `?test=1`. Keep harness scripts in the scratchpad.
- **Node harness:** load `js/endless.js` then `js/sim.js` in a `vm` context with `window = {}`.
- **Per-tick repro and script-derived data** (compare against SPEC.md character by character) expose what totals hide (M14, M20).
- **Endless soak:** several seeds, thousands of ticks. M15: six seeds × 3,000 ticks, glitch frozen. M20: three seeds × 20,000 ticks with `givePower` every 150 ticks, plus one frozen-glitch game.
- **Results:** M13 120/123 then 123/123. M14 128/129, 128/129, then 129/129. M15 136/136 on attempt 1 (39 turns, $0.159). M19 160/160 on attempt 1. M20 165/165 on attempt 1 (37 turns, $0.042). Sessions cover M13–M15, M19 and M20; M16–M18 are untested.
