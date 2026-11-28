# Workflow that worked

- **Read the current workspace first.** In the second M13 attempt the endless engine already existed. That attempt found the one missing hook, added it, and passed 123/123 in 18 turns ($0.094). The first attempt took 43 turns ($0.485) and passed 120/123.
- **Use the verifier's failure lines as the checklist.** Each line gives the criterion ID, its category and the error. Fix those first, then re-run.
- **Do not close a failing criterion with "cannot reproduce, no change".** M14 attempt 2 did this and the verifier still failed at 128/129. If you cannot reproduce it, re-read the spec formula and the verifier's numbers, and make the code match the spec's literal wording, then re-check.
- **Check your own numbers before blaming the engine.** Wrong step counts and wrong expected values cost M14 attempt 1 two edits.
- **Keep shell commands simple.** Compound commands (`&&`, `|`, `;`), `cd` inside a compound, heredocs, and braces next to quotes were rejected or needed approval. Write scripts with the Write tool and run `node <file>` alone.
- **Playwright:** a script in the scratchpad that requires a local `node_modules/playwright` failed, because the workspace has none. Require Playwright by its global module name. Use `file://` with `?test=1`, collect page errors, and assert on `getState()`.
- **Node harness:** load `js/endless.js` then `js/sim.js` into a `vm` context with `window = {}`, then call `SparkSim.create` or the exposed hooks.
- **Step through phases before measuring:** title, then ready (120 ticks), then playing.
- **Step-by-step repro:** measure the per-tick delta, not only the total. This exposed the catch-up exit in M14 attempt 3.
- **Derive data by script:** extract templates and tables from SPEC.md by script, then compare them character by character.
- **Finish with a broader classic check.** Both M13 and M14 ran only spot checks of earlier milestones.
- **Results so far:** M13 — 120/123, then 123/123. M14 — 128/129, 128/129, then 129/129 (attempt 3). The sessions cover M13 and M14 only. Later milestones are untested.
