# Workflow for the next milestones

1. Start by listing the workspace. Earlier milestone work persists in js/ (for example endless.js and sim.js from M13). Read the existing code before writing new code. Attempt 2 finished in 21 turns and $0.105 this way, against 35 turns and $0.196 for attempt 1, which rebuilt more.

2. Read SPEC.md in chunks. The file is about 73 KB, so use offset and limit. Read the milestone's section (for M13: section 14) and the acceptance criteria in section 11. Read sim.js and main.js in full before editing, since hooks and wrappers live there.

3. Make small, targeted edits to sim.js. Keep classic code paths unchanged. Gate new behaviour on the endless mode flag.

4. Verify with scripts run by node:
   - Write check scripts with the Write tool. Inline `cat <<EOF` heredocs and compound `cd && ...` commands were rejected by the shell in both attempts. Use absolute paths in node calls.
   - Use `require('playwright')` with a file:// URL to index.html plus `?test=1`. Assert no page errors.
   - For pure modules, load them in node with `global.window = {}` and `require`, then read `window.SparkEndless`.
   - Run a static grep over js/ and index.html for `Math.random`, `eval(`, `new Function`, and `http(s)://`. Attempt 2 passed this.
   - Run a classic regression check: classic `reset()` gives `endless: null`, phase timing, and movement.

5. Before finishing, check each hook named in the criteria (see pitfalls.md item 1). Report the results honestly, and say that the verifier decides.
