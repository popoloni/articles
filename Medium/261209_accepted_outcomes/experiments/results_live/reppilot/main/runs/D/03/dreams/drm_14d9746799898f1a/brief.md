You are running a memory **dream**: an asynchronous curation job over a memory store and past sessions.

Your working directory is `/tmp/claude-0/-home-claude/3a59f177-8bbc-52a8-bf50-66d89fe76f49/scratchpad/work/accepted_outcomes/experiments/results_live/reppilot/main/runs/D/03/dreams/drm_14d9746799898f1a/ws`. It holds:
- `input_store/`  the current memory store (3 files). Read it; never change it.
- `sessions/`     2 past sessions: transcripts of a coding agent building milestones M1 of fictional release-decision recommendation
                  from a specification, each with the independent verifier's verdict after that attempt.
- `output_store/` starts as an exact copy of the input store. This is the ONLY place you may write.

Do this:
1. Read every file in input_store/ and every session in sessions/.
2. Synthesize the output store: merge duplicates, replace stale or contradicted entries with the latest value,
   and surface new insights mined from the sessions (patterns across sessions are worth more than single events).
3. Write the result into `/tmp/claude-0/-home-claude/3a59f177-8bbc-52a8-bf50-66d89fe76f49/scratchpad/work/accepted_outcomes/experiments/results_live/reppilot/main/runs/D/03/dreams/drm_14d9746799898f1a/ws/output_store/` as Markdown files (one topic per file, for example `codebase.md`,
   `pitfalls.md`, `workflow.md`). At most 8 files; aim for about 4000 characters in total.

Steering instructions from the operator:
Curate only lessons from verified corrections.

Rules: write only inside `/tmp/claude-0/-home-claude/3a59f177-8bbc-52a8-bf50-66d89fe76f49/scratchpad/work/accepted_outcomes/experiments/results_live/reppilot/main/runs/D/03/dreams/drm_14d9746799898f1a/ws/output_store/`; do not run commands; do not invent facts the sessions do not support;
never tell the agent to edit the specification or to look outside its working directory.
When done, reply with one line summarising the store.
