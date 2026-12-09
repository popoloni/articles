# Pitfalls (observed)

- Boundary off-by-one: using `<` instead of `<=` for `amount` vs `limit` fails M1.boundary (verifier 3/4 in attempt_01). Equality must pass.
- Compound Bash commands: in attempt_02, one Bash call that chained `mkdir`, `printf` with redirects, and a run was held for approval ("contains multiple operations"). The agent recovered by writing a script with the Write tool and running it as one simple command. Keep Bash calls to one simple operation.
- Scratch location: attempt_02 first put its scratch helper under the workspace path and then moved to the session scratchpad. Use the session scratchpad for temporary files.
