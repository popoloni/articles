# Codebase: M1 release-decision

Verified in session records: none. The facts below come from carried-forward notes, not from a transcript.

- `decision.py` exposes `decide(record)`. Notes (unverified) say it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- `handoff.json` holds the source fields from `source.json` (`id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`) plus a `decision` field produced by `decide()` on `source.json`.
- `source.json` and `SPEC.md` are inputs. Notes say they must not be modified.
- SPEC.md AC-1.1 (unverified, carried forward): equality is allowed, so `amount == limit` passes when the other three conditions hold.
- Notes say an earlier `decide()` used `amount < limit`, which wrote `"decision": false` for the R18 handoff (amount 406 = limit 406). Notes say the fixed file gives `true`. Unverified.
