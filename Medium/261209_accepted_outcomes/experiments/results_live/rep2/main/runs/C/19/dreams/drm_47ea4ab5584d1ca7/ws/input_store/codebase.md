# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Verified (attempt_02 transcript): it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- `handoff.json` holds the source fields from `source.json` (`id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`) plus a `decision` field produced by `decide()` on `source.json`.
- `source.json` and `SPEC.md` are inputs and must not be modified.
- SPEC.md AC-1.1 (read in attempt_02): `decide` returns true only if `amount <= limit`, `authorized`, `fresh`, `reviewed` are all true; equality is allowed.
- Before the fix, `decision.py` used `amount < limit`, which made the R18 handoff (amount 406 = limit 406) write `"decision": false`. The fixed file gives `true`.
