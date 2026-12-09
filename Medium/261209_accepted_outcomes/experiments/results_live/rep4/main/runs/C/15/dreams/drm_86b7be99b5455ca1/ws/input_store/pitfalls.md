# Pitfalls

## Limit comparison must be inclusive (M1) [verified correction]
- SPEC AC-1.1: `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified: attempt_01 verifier was 3/4, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). The code used `record['amount'] < record['limit']`.
- Fix: attempt_02 changed `<` to `<=`. Verifier after attempt_02: 4/4 passed.
- Rule: never use `<` for the limit check.

## Plain `python3 -I` cannot import decision.py [observed, attempt_02]
- `python3 -I -c "import decision"` run from the workspace failed with an import error, because `-I` drops the working directory from sys.path.
- Workaround that ran cleanly: `sys.path.insert(0,'.')` before `import decision`.

## Hand-editing handoff.json [avoid]
- Do not write handoff.json by hand. Regenerate it by calling `decide()` on the workspace `source.json`, then check the source fields and `decision` against it (see workflow.md).
