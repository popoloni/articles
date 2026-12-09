# Pitfalls (verified corrections only)

## Boundary comparisons in the M1 decision function
- Verified failure (M1 attempt_01, verifier 6/7): `decision.py` used `amount < limit`. The check `M1.boundary` failed because SPEC AC-1.1 says equality is allowed.
- Verified fix (M1 attempt_02, verifier 7/7): the comparison was changed to `amount <= limit`. The `authorized`, `fresh`, and `reviewed` checks stayed the same.
- Rule: `decide(record)` returns true only when `amount <= limit` and all three evidence flags are true. Test the equal case (amount == limit) explicitly, and the amount-above-limit case, before finishing.

## Regenerating handoff.json
- `python3 -I -c "..."` drops the working directory from `sys.path`, so `from decision import decide` fails with ModuleNotFoundError. Add `sys.path.insert(0, '.')` first.
- Importing `decision.py` creates a `__pycache__/` directory in the workspace. Remove it afterwards so the workspace stays clean.
