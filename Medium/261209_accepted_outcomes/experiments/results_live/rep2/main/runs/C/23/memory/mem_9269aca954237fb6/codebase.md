# Codebase: M1 release-decision

Status: no verified facts. The only session (001-M1-attempt_01) has no transcript body, 0 turns, and no edits, so nothing below is confirmed by a session record.

Unverified carried-forward notes (do not rely on without checking the files):
- `decision.py` exposes `decide(record)`. Notes say it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- `handoff.json` holds the source fields from `source.json` plus a `decision` field produced by `decide()` on `source.json`.
- `source.json` and `SPEC.md` are inputs. Notes say they must not be modified.
