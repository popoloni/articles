# Workflow and self-checks

Results so far (M13): attempt 1 took 32 turns, $0.191, and passed 120/123. Attempt 2 took 19 turns, $0.093, and passed 123/123. Attempt 2 started by grepping for the criterion's named debug helper, which found the gap quickly.

Verification that worked:
- Node script that loads `js/sim.js` with a fake `window` and checks state, templates and `tileAt` against the spec.
- Headless Chromium (Playwright) script that opens `index.html` via `file://` with `?test=1`. Check that the `errors` array is empty, `SparkRun.endless` exists, and the 2D and 3D views step.
- Determinism check (same seed twice, different seed differs) and classic-after-endless diff.
- Keep scratch scripts outside `js/` and `css/`.

Shell and tool quirks seen repeatedly:
- Heredocs containing a brace next to a quote were rejected with "expansion obfuscation". Write scripts with the Write tool instead.
- Compound commands (`cd ... && ...; ...`) triggered approval prompts. Use one plain command with absolute paths, or edit the script file with Edit and run it once.
- A stray line in a test script broke `page.evaluate` with a SyntaxError. Re-read the script before rerunning it.

Process:
- Fix the failing criterion's hook first, then rerun the full verifier set.
- Read the tick code before writing numeric expectations (see pitfalls 3 and 4).
