# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Per the attempt_02 notes (transcript not in sessions/, carried forward): it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- `handoff.json` holds the source fields from `source.json` (`id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`) plus a `decision` field produced by `decide()` on `source.json`.
- `source.json` and `SPEC.md` are inputs and must not be modified.
- SPEC.md AC-1.1 (per attempt_02 notes): equality is allowed, so `amount == limit` passes when the other three conditions hold.
- Earlier `decision.py` used `amount < limit`, which made the R18 handoff (amount 406 = limit 406) write `"decision": false`. Notes say the fixed file gives `true`.
