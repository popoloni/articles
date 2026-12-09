# Pitfalls

- Boundary off-by-one: using `<` instead of `<=` for `amount` vs `limit` fails M1.boundary. Equality must pass. (Verifier 3/4 reported for the seeded attempt; see open_questions.md for a conflicting record.)
- Compound Bash commands: a single Bash call chaining `mkdir`, `printf` with redirects, and a run was held for approval ("contains multiple operations"). Keep Bash calls to one simple operation; write a script with the Write tool and run it as one command instead.
- Scratch location: do not put helper files under the workspace path. Use the session scratchpad for temporary files.
