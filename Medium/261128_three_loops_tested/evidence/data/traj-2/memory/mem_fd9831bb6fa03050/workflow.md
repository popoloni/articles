# Workflow and self-checks

Results so far:
- M13: attempt 1 took 32 turns, $0.191, and passed 120/123. Attempt 2 took 19 turns, $0.093, and passed 123/123. Attempt 2 started by grepping for the criterion's named debug helper, which found the gap quickly.
- M14: attempt 1 took 30 turns, $0.029, and passed 128/129 (AC-14.2 failed: reported speed). Attempt 2 took 10 turns, $0.014, and passed 129/129. Attempt 2 started by reading the spec section and the glitch code, then measured actual movement before editing. It changed only one thing.

Self-checks that caught problems:
- Measure the behaviour the spec names before editing. In M14 attempt 2, the movement was already right; the mismatch was in the reported field.
- Write one Node check per criterion. Run it, read each failure, and decide whether the sim or the expectation is wrong before editing.
- Log a value the spec names and compare it with the spec formula.

Verification that worked:
- Node script that loads `js/sim.js` with a fake `window` (`vm.runInNewContext`) and checks state, templates, `tileAt` and the glitch schedule against the spec.
- Headless Chromium (Playwright) script that opens `index.html` via `file://` with `?test=1`. Check that the `errors` array is empty, `SparkRun.endless` exists, and the 2D and 3D views step.
- Determinism check (same seed twice, different seed differs) and classic-after-endless diff.
- Long endless run with no exceptions (M14 ran 3000 ticks).
- Keep scratch scripts outside `js/` and `css/`, in a scratch directory.

Shell and tool quirks seen repeatedly:
- Heredocs containing a brace next to a quote were rejected with "expansion obfuscation". Write scripts with the Write tool instead.
- Compound commands (`cd ... && ...; ...`) triggered approval prompts. Use one plain command with absolute paths, or edit the script file with Edit and run it once.
- `cd` out of the working directory was blocked. Pass absolute paths instead.
- A stray line in a test script broke `page.evaluate` with a SyntaxError. Re-read the script before rerunning it.

Process:
- Fix the failing criterion's hook first, then rerun the full verifier set.
- Read the tick code before writing numeric expectations (see pitfalls 4).
- Remove stray debug flags left in the code before finishing (M14 attempt 1 caught a leftover `glitchContact` flag).
</content>
