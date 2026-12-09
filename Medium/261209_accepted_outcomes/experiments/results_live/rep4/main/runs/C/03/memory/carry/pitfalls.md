# Pitfalls (verified corrections only)

## Amount limit is inclusive (M1, verified)
- Failure: attempt_01 used `amount < limit` in `decision.py`. The verifier failed M1.boundary, which requires amount == limit to be allowed when all other conditions hold.
- Fix: attempt_02 changed the check to `amount <= limit`. The verifier then passed 4/4.
- Rule: SPEC AC-1.1 uses inclusive equality. Use `<=` for the amount check. Keep `authorized`, `fresh`, and `reviewed` as required-true conditions.
- Check the boundary explicitly (amount == limit, with all other flags true) before finishing.

## Single-session observation (not yet a pattern)
- Running `python3 -I -c "import decision"` from the workspace failed with an import error, because `-I` drops the working directory from `sys.path`. Running without `-I` worked. Use plain `python3` to import local modules.
