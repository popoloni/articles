# Pitfalls (verified only)

## Boundary check must be inclusive (recurring)
- attempt_01 (seeded, 0 turns): verifier 6/7 passed. FAIL M1.boundary: amount == limit must be allowed when all other conditions hold.
- attempt_02 (10 turns): decision.py used `record['amount'] < record['limit']`, which rejected amount == limit. Changed to `<=`. Verifier 7/7 passed.
- Lesson: use `<=` for the amount check. Test the equal-to-limit case explicitly.

## Python `-I` import
- `python3 -I -B -c "import decision"` failed with ModuleNotFoundError, because -I drops the current directory from sys.path.
- Fix used: `sys.path.insert(0, '.')` before importing decision. Keep `-B` so no __pycache__ is written.

## Corrections to earlier notes
- The earlier 6/7 / M1.boundary removal was wrong. The session file records it, so it is restored here.
- Claims that decide() omitted `fresh` and that handoff.json had a stale version (3 vs 4) are not supported by attempt_02's transcript (decide() checked `fresh`; handoff version was 4, matching source). Dropped.
