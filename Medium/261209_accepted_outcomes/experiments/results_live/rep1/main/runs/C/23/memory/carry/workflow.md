# Workflow

## Verified procedure
- None yet. No passing session with a recorded transcript exists in this batch.

## Working steps (unverified checklist, from the earlier store)
1. Read SPEC.md and source.json. Treat SPEC.md as read-only.
2. Check for existing decision.py and handoff.json from earlier attempts.
3. Make decide() satisfy AC-1.1 and AC-1.3.
4. Regenerate handoff.json by calling decide(); copy source fields unchanged and set only `decision`. Do not hand-edit `decision`.
5. Re-parse handoff.json and confirm its fields match source.json and `decision` equals decide(source).
6. Report the verifier result only after it is available.
