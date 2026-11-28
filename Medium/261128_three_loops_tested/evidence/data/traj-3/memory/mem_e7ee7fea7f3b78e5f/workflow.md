# Workflow that worked (fewer attempts, fewer turns)

- **Read first, then grep the hook chain.** Attempt 2 finished in 16 turns (verifier 123/123); attempt 1 took 46 turns and still had 3 crashes. Attempt 2 read the spec §14 and then traced the failing call (`S.debug.clearDrones`) to `main.js` and `sim.js` before editing.
- **Keep scratch files out of the project.** Put test scripts in the session scratchpad, not in `js/`, `css/`, or a new folder in the workspace. Attempt 2 created an empty `scratch/` folder by mistake and had to remove it.
- **Shell quoting:** compound bash commands with brace expansion and quotes were rejected (`Contains brace with quote character`), and a `sed -i` chain needed approval. Write scripts with the Write tool, then run `node <file>` in a separate command. Use the Edit tool for in-file changes.
- **Self-checks that caught real problems:**
  - Node: `new vm.Script(fs.readFileSync(f))` for syntax on `sim.js`, `main.js`, `view3d.js`.
  - Node: compare template rows and widths to §14.11; compare chunk sequence to `mulberry32(seed+1000)`.
  - Node: diff a fresh classic `reset()` state against the state after an endless game.
  - Browser (Playwright, `file://…index.html?test=1`): run an endless game, check endless state keys, assert no page errors.
  - Classic regression: run a 20,000-tick soak and the level-complete rule (AC-2.10) after each change to the sim.
- **Check the hook surface, not just the logic.** The verifier calls debug methods by name. A missing method fails a whole group, even when the logic is right.
