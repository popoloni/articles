# Workflow that worked

- **Start with the verdict.** Read the verifier's failures, then the relevant code. M13 attempt 1 spent 52 turns; attempt 2 spent 25 by fixing only what the verdict named. M14 attempt 1 took 30 turns and attempt 2 took 16 by changing one line.
- **Check for partial work.** The workspace carries over between attempts. Grep first, e.g. `grep -n "glitch\|endless\|debug" js/sim.js js/main.js`.
- **Fix the harness before the sim.** Most M14 attempt 1 failures were harness errors: a glitch placed where it killed Spark at once, an expectation one tick early, and a stale position after 120 ticks of movement. Before concluding the sim is wrong, confirm the preconditions (phase, position, tick count) with `getState()`.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk, and the edit tool then warned the file had changed. Re-read before editing code that depends on it.
- **Node harness.** Load `js/sim.js` in a `vm` context with `window: {}` and use `window.SparkSim.create()`. Drive it with `step(n)`, `setPlayer`, `setGlitch` and `getState()`. Keep scripts in the scratchpad, not the game folders.
- **Shell and tool limits seen in M14.** `sed -i` and heredocs containing braces were refused or needed approval. `cd` outside the working directory was blocked. Command substitution inside an env assignment (`NODE_PATH=$(npm root -g)`) needed approval. Writes outside the working directory were refused. Use the Edit tool for source changes and the Write tool for scratch scripts, then run `node <file>` as one command. Do not add stray no-op commands.
- **Self-checks that caught real issues:** diff a classic reset against endless fields; load the page headlessly from file:// to confirm no page errors and that the hook is exposed; run a 20000-tick random-input soak; grep `Math.random` and `http(s)://` in js/ (determinism and no-network rules).
- **Test classic too** after touching shared sim code (movement, tunnel wrap, bit counts).
