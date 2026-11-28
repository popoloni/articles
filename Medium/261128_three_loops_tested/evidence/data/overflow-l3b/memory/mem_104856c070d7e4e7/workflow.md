# Workflow that worked

- Read SPEC.md in chunks (`grep -n "^## \|^### "` then `sed -n`), focusing on §6, §11 for the milestone, and §14. Plan from the ACs, not from memory.
- Check the existing code before editing. M13 found most endless logic was already present, so the real gaps were the debug helpers and small rules. Grep for `endless`, `glitch`, `drone` first.
- Keep classic paths behaviour-identical. Guard endless-only code with the game mode check.
- Verify with a Playwright script on `file://…/index.html?test=1` plus a soak (random input, many ticks, check invariants and console errors). Use the Node `vm` approach for pure-sim checks.
- Write test scripts with the file-write tool into the scratchpad. Bash calls that combine `cd`, heredocs with braces/quotes, or several operations were rejected and cost retries. Run one simple `node <absolute path>` per call.
- Before finishing, grep the shipped files for banned literals (`https?://`, `Math.random`, `eval`) and syntax-check JS.
- Test bugs were common (wrong expectations, teleports, wrong row). When a check fails, first confirm the expectation against the spec before changing the code.
