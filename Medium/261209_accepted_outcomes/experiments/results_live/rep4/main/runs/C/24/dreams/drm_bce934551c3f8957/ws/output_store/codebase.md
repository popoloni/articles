# Codebase: M1 decision task

- Workspace files (confirmed by attempt_02 reads): `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- SPEC.md AC-1.1: `decision.py` exposes `decide(record)`, which returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- SPEC.md AC-1.3 (as cited in attempt_02): `decide()` only returns a Boolean and writes nothing.
- `decide()` after the fix: `return bool(record['amount'] <= record['limit'] and record['authorized'] and record['fresh'] and record['reviewed'])`.
- `handoff.json` holds the source fields plus `decision`. attempt_02 checked that every source key matches.
- `source.json` values differ between runs. attempt_02's record: id R24, amount 508, limit 508, all evidence flags true, version 4, source_ref EVID-24-v4. Read it fresh.
