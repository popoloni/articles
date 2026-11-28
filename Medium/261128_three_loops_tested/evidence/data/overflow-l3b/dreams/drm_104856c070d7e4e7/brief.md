You are running a memory **dream**: an asynchronous curation job over a memory store and past sessions.

Inputs in this directory:
- `input_store/`  the current memory store (0 files). Read it; never change it.
- `sessions/`     5 past sessions: transcripts of a coding agent building milestones M13, M14, M15, M16 of a browser game
                  from a specification, each with the independent verifier's verdict after that attempt.
- `output_store/` starts as an exact copy of the input store. This is the ONLY place you may write.

Do this:
1. Read every file in input_store/ and every session in sessions/.
2. Synthesize the output store: merge duplicates, replace stale or contradicted entries with the latest value,
   and surface new insights mined from the sessions (patterns across sessions are worth more than single events).
3. Write the result into output_store/ as Markdown files (one topic per file, for example `codebase.md`,
   `pitfalls.md`, `workflow.md`). At most 8 files and 10000 characters in total.

Steering instructions from the operator:
Focus on lessons that would let a coding agent implement the NEXT milestones of this same spec in this same codebase with fewer failed attempts: where things live in the code (files, functions, hook wiring), mistakes that made the verifier fail and how they were fixed, spec details that were easy to misread, and self-checks that caught problems. Ignore one-off chatter and anything specific to a single criterion that will not recur. Keep every entry short, general and actionable.

Rules: write only inside output_store/; do not run commands; do not invent facts the sessions do not support;
never tell the agent to edit the specification or to look outside its working directory.
When done, reply with one line summarising the store.
