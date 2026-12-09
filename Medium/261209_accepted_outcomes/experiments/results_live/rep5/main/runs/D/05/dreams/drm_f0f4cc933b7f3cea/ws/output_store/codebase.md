# Codebase: M1 release-decision contract

Status: carried over from earlier notes. Not re-verified against any session in this batch; treat as unconfirmed.

- `decision.py` is expected to expose `decide(record)`.
- Intended rule (AC-1.1, as previously quoted): true only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true.
- `handoff.json` is expected to hold the fields of source.json plus `"decision"` from `decide()`.
- Source record values differ per attempt. Read source.json each time; do not reuse example values.
