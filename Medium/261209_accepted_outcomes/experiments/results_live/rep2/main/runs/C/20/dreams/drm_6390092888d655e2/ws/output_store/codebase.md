# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. It returns a plain Boolean that is true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true (SPEC AC-1.1; equality allowed). Verified by the attempt_02 verifier (4/4).
- `handoff.json` holds the source fields (`id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`) plus `decision`, which is produced by `decide()` on `source.json`.
- `source.json` and `SPEC.md` are inputs and must not be modified.
- Seeded starting state (attempt_01 / attempt_02): `decide()` used `amount < limit`. Record R20 (amount 438, limit 440, all flags true, version 4, source_ref EVID-20-v4) gives `decision: true` under either comparison, so the R20 handoff is not what the boundary fix changes; the fix only matters when amount == limit.
