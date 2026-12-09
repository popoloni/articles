# Pitfalls (verified)

- **Strict inequality on the amount limit fails M1.boundary.** Attempt_01 used `<` and the verifier returned 3/4 with FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). Use `<=`. Attempt_02 made this change and the verifier returned 4/4.
- **Handoff decision should come from `decide()`, not a hand edit.** Attempt_02 regenerated `handoff.json` by running `decide()` on `source.json` and cited AC-1.2 for not hand-editing the value. The verifier passed that attempt. No session tested a hand-edited handoff, so this is an observed practice, not a proven failure case.
- **Use the actual working directory for paths.** In attempt_02 the first Read calls used a guessed absolute path and failed. The working directory was the correct location; list it first.
- **The agent's own checks are not the pass criterion.** Attempt_02 said it had not run the hidden tests and checked by reading files. The verifier's verdict is the record of pass or fail.
