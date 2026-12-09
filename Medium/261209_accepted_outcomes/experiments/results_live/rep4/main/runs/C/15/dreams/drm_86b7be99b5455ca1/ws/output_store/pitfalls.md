# Pitfalls

## Limit check must be inclusive (M1)
- SPEC AC-1.1: `decide(record)` returns True only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality must pass.
- Never use `<` for the limit check. This rule comes from the spec text.
- Unverified history: an earlier store said a `<` version failed M1.boundary and a `<=` fix passed. The only session on file (attempt_01) shows verifier 4/4 with 0 executor turns, so that fail/fix history is not confirmed here.

## `python3 -I` cannot import decision.py
- `python3 -I -c "import decision"` run from the workspace fails, because `-I` drops the working directory from sys.path.
- Workaround: `sys.path.insert(0,'.')` before `import decision`.
- Source: earlier notes only; not shown in the session on file.

## Do not hand-edit handoff.json
- Regenerate it by calling `decide()` on the workspace `source.json`, then check the source fields and `decision` against it (see workflow.md).
