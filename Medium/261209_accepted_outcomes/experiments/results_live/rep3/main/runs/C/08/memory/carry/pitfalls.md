# Pitfalls

- Limit comparison: the spec allows equality. Use `amount <= limit`, not `<`. This is the recorded fix for the boundary check, but the change is not yet confirmed by a transcript (see milestones.md).
- Hand-typed evidence drifts: a hand-written `handoff.json` carried a stale `decision`. Generate it from `source.json` by copying the record and adding `decision = decide(record)` so fields are not retyped.
- Leftover artifacts: importing `decision` from the workspace can create `__pycache__`. Remove it before finishing.
- Verify store claims against session files before trusting them. Session 001 is recorded as 3/4 in an earlier entry, but its session file shows 4/4 with no transcript. Do not rely on either number without the transcript.
- Do not edit `SPEC.md` or `source.json`.
