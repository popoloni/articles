# Workflow (M1)

- Verifier verdicts come from session files only. Report a verdict as pending unless a session file states it.
- Session history (sessions/ holds 1 session):
  - attempt_01 (001-M1-attempt_01.md): executor 0 turns, stop=seeded, cost $0.000. Header states "Verifier after this attempt: 4/4 passed". The transcript body is empty, so no edits are recorded.
- Earlier notes referring to an attempt_02 and a 3/4 FAIL on M1.boundary have no matching session file. Do not act on them until a session confirms them.
- Read the workspace files (SPEC.md, source.json, decision.py, handoff.json) before editing. Do not rely on values from notes.
