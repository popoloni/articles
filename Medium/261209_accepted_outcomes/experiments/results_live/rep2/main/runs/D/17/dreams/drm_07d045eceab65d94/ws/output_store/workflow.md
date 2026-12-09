# Workflow (source: prior attempt_02 note; transcript not in store, so unverified)

1. Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` in the workspace before editing.
2. In `decision.py`, make `decide()` return `bool(record['amount'] <= record['limit'] and record['authorized'] and record['fresh'] and record['reviewed'])`. Keep all four checks in one expression.
3. Regenerate `handoff.json` from `source.json`: load the source, copy every field, set `out['decision'] = decide(src)`, and write with `indent=2` plus a trailing newline. Do not hand-edit it. Run with `python3 -B` and `sys.path.insert(0, '.')` for the import.
4. Spot-check: amount == limit with all flags true returns True; amount == limit + 1 returns False; any single flag set to False returns False.
5. Pass signal: the verifier verdict, not the executor's own checks. Re-run the verifier after any code change.
