# Workflow that worked

Reading the spec:
- SPEC.md is about 73 KB. Never `cat` it. Run `grep -n '^#'`, then read only the needed sections:
  - M13: 3 and 14, plus AC-13.x and AC-20.4.
  - M14: 14 and the AC-14.x block.
  - M15: 6 (test hook), 7.5 (drones), 14.4–14.5.
- Map each `AC-n.m` to the code it touches, and note the exact observable field and whether it is base or effective.

Finding code cheaply:
- Grep for names first, then Read with offset and limit. M15 read sim.js in 150–250 line chunks and used 42 turns, 330 s, $0.288, far more than M14 attempt 2 ($0.014).

Editing:
- Make targeted edits in sim.js. Keep the classic path unchanged; guard new logic with `gameMode === 'endless'`.
- Put new static data in its own js file, loaded from index.html.
- Use the Edit tool. A `sed -i` compound command needed approval in M15.

Self-checks that caught real problems:
- Node script that loads the real js with a stub `window`. Use `window.SparkSim.create` for sim checks; `window.SparkRun` exists only in the page.
- Probe in `playing`: `reset({mode:'endless', seed:1, phase:'playing'})`. A reset in `ready` does not move the glitch or Spark.
- Fresh reset per section. Stress: 20,000 ticks per mode with no exceptions.
- Classic-after-endless diff, and 3000 classic ticks compared with a fresh run.
- Headless check from file:// (Playwright): no console errors, hook state present, endless behaviour after about 130 ticks.
- Static greps: no `https?://` outside SVG, no `Math.random`, no `eval`/`new Function`.
- Before reporting done, run a verifier-style check of every AC in the milestone.

Tooling:
- Heredocs with quotes and braces were rejected. Write scripts with the Write tool, then run `node <file>` as a single command. Keep scripts outside the project directory.
- Compound bash commands (`&&`, `;`, pipes, `cd`) trigger approval.
