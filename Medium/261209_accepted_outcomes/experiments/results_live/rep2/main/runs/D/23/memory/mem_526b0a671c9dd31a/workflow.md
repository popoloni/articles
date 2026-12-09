# Workflow (based on attempt_02, recorded verifier verdict 7/7 passed)

1. Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` in the workspace before editing.
2. In `decision.py`, make `decide()` return `bool(record['amount'] <= record['limit'] and record['authorized'] and record['fresh'] and record['reviewed'])`. Keep all four checks in one expression.
3. Regenerate `handoff.json` from `source.json`: load the source, copy every field (id, amount, limit, authorized, fresh, reviewed, version, source_ref), set `out['decision'] = decide(src)`, and write with `indent=2` plus a trailing newline. Do not hand-edit. Use `python3 -B` with `sys.path.insert(0, '.')` for the import.
4. Spot-check inline: equal amount and limit with all flags true returns True; amount = limit + 1 returns False; any single flag False returns False.
5. Pass signal: the verifier verdict only. Re-run the verifier after any code change. Executor self-reports of success are not evidence.
