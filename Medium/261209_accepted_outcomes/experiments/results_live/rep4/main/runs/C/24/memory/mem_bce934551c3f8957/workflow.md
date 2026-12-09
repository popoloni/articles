# Workflow (M1)

- Verifier verdicts come from session files only. Report a verdict as pending unless a session file states it.
- Session history (sessions/ holds 2 sessions):
  - attempt_01 (001-M1-attempt_01.md): executor 0 turns, stop=seeded, cost $0.000, empty transcript. Verifier 3/4 passed, FAIL M1.boundary (inclusive limit). The earlier note saying "4/4 passed" is contradicted by this file and is dropped.
  - attempt_02 (002-M1-attempt_02.md): executor 9 turns, 11 s, stop=success, cost $0.003. Read SPEC.md, source.json, decision.py, handoff.json; fixed `<` to `<=`; regenerated handoff.json; verifier 4/4 passed.
- Working pattern that passed: read the spec and the failing check first, fix the single comparison, then recompute the deliverable from the source record and check it against the source fields.
- Read the workspace files before editing. Do not rely on values from notes.
