# Workflow that worked

- **Start with the verdict.** Read the verifier's failures, then the relevant code. Attempt 1 spent 52 turns; attempt 2 spent 25 by fixing only what the verdict named.
- **Check for partial work.** The workspace carries over between attempts, so check existing code (e.g. `grep -n "endless\|debug"`) before writing new code.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk, and the edit tool then warned that the file had changed. Re-read before the next edit that depends on surrounding code.
- **Harness in Node.** Load `js/sim.js` in a `vm` context with `window: {}` and read `window.SparkRun`/sim exports. Put test scripts in a scratch location, not in the game folders.
- **Shell limits.** Heredocs containing braces with quotes and compound `&&`/`||` chains were refused. Write scripts with the Write tool and run them as single commands.
- **Self-checks that caught real issues:** diff a classic reset against endless fields; a headless browser load from file:// to confirm no page errors; a 20000-tick random-input soak; grep for `Math.random` and `http(s)://` in js/ (determinism and no-network rules).
- **Test the classic game too** after touching shared sim code (movement, tunnel wrap, bit counts).
