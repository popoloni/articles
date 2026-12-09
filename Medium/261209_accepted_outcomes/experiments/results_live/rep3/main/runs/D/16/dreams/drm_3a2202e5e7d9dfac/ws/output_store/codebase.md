# Codebase (M1 workspace)

- Spec M1 (AC-1.1): `decision.py` exposes `decide(record)`, which returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.3: `decide` has no side effects.
- `source.json` holds the evidence record (id, amount, limit, authorized, fresh, reviewed, version, source_ref). Do not edit it.
- `handoff.json` holds the eight AC-1.2 fields copied unchanged from `source.json`, plus `decision` set to the Boolean `decide(record)`.
- Latest record seen (session 002, verifier 7/7 pass): R16, amount 371, limit 372, authorized/fresh/reviewed true, version 3, source_ref `EVID-16-v3`. Decision is true.
- The record changes between sessions. Always re-read `source.json` rather than trusting these values.
