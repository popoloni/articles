# Pitfalls (verified corrections only)

## Boundary check failed because decide() used `<` instead of `<=` (verified)
- Verifier verdict after attempt_01 (sessions/001-M1-attempt_01.md): 6/7 passed, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Cause, read from attempt_02 transcript: `decision.py` returned `record['amount'] < record['limit'] and ...`, which rejects equality.
- Fix that was applied: `amount <= limit`, keeping `authorized`, `fresh`, `reviewed` as separate checks.
- Verifier verdict after attempt_02 (sessions/002-M1-attempt_02.md): 7/7 passed.
- Correction to the earlier store: the note saying attempt_01 scored 7/7 was wrong; the session file records 6/7.

## Local checks are not the hidden verifier (verified)
- attempt_02 ran local checks only and said so. The hidden verifier was not run by the agent, so its result is known only from the recorded verdict.

## Python import under `-I` (verified)
- `python3 -I -B -c "from decision import decide"` failed with ModuleNotFoundError in attempt_02, because `-I` drops the working directory from sys.path.
- Fix that worked: add `sys.path.insert(0, '.')` before the import.
