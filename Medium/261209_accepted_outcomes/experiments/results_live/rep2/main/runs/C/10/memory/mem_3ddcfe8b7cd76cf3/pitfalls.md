# Pitfalls

- Boundary off-by-one: a `<` comparison between `amount` and `limit` is the known failure mode for M1.boundary, since equality must pass. The prior store records a 3/4 FAIL for attempt_01, but the current session file records 4/4 passed for attempt_01 with an empty transcript. This conflict is unresolved; see open_questions.md.
- Compound Bash commands: a single Bash call chaining `mkdir`, `printf` with redirects, and a run was held for approval ("contains multiple operations"). Carried forward from the prior store; no session transcript here confirms it.
- Scratch location: do not put helper files under the workspace path. Use the session scratchpad for temporary files. Carried forward from the prior store.
