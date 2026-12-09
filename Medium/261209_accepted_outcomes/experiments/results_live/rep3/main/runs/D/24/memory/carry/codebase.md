# Codebase (M1 workspace)

- Spec M1 (SPEC.md in the workspace):
  - AC-1.1: `decision.py` exposes `decide(record)`, returning Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
  - AC-1.2: `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) copied unchanged from `source.json`, plus `decision` set to the Boolean `decide(record)`.
  - AC-1.3: `decide` has no side effects.
- `source.json` is the evidence record. Do not edit it.
- Reported (not in a transcript on disk): after the later attempt, `decide()` checks all four conditions including `fresh`. Check the current `decision.py` before relying on this.
- Stored record values are not verified. Re-read `source.json` rather than trusting memory.
