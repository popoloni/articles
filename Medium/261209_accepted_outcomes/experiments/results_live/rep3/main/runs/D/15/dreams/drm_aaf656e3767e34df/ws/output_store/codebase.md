# Codebase (M1 workspace)

- Spec M1 (AC-1.1): `decision.py` exposes `decide(record)`, which returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.3: `decide` has no side effects.
- `source.json` holds the evidence record (id, amount, limit, authorized, fresh, reviewed, version, source_ref). Do not edit it.
- `handoff.json` holds the eight AC-1.2 fields copied unchanged from `source.json` (id, amount, limit, authorized, fresh, reviewed, version, source_ref), plus `decision` set to the Boolean `decide(record)`.
- Latest record seen (session 002, verified by the verifier's 7/7 pass): R15, amount 355, limit 355, authorized/fresh/reviewed true, version 3, source_ref `EVID-15-v3`. Its decision is true.
- The record may change between sessions. Always re-read `source.json` rather than trusting these values.
