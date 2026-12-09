# Pitfalls (verified corrections only)

## Strict vs inclusive limit (M1.boundary)
- Symptom: attempt_01 verifier verdict 3/4, FAIL M1.boundary: amount == limit was rejected.
- Cause: decide() in decision.py used `record['amount'] < record['limit']`.
- Fix (attempt_02, verdict 4/4): changed to `<=`, as SPEC AC-1.1 requires ("Equality is allowed").
- Lesson: when the spec says a limit is inclusive, check the equality case explicitly.

## Derived artifact left stale
- In attempt_02, handoff.json still had `decision: false` after the comparison was wrong. It was regenerated from source.json with `decision: true`.
- Lesson: when a decision changes, regenerate dependent artifacts and check that the stored decision equals decide(source). The 4/4 verdict supports this fix.

## Interpreter flag
- In attempt_02, `python3 -I` failed to import the local `decision` module (Bash exit 1). Rerunning without `-I` worked.
- Lesson: `-I` drops the working directory from sys.path, so local-module checks need a plain `python3`.
