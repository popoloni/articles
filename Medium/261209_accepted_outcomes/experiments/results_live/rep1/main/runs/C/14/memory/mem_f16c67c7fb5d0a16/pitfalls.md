# Pitfalls

## Verified corrections
- Boundary bug (M1.boundary): `decision.py` used `record['amount'] < record['limit']`, which violates AC-1.1. Fix it to `<=`. attempt_02 made this change and its checks passed; the verifier then reported 4/4. Check the boundary: 304 vs 304 returns true, 304 vs 303 returns false.
- Stale handoff: do not hand-edit `handoff.json`. Regenerate its `decision` by running the source record through `decide()` after any fix.

## Tooling friction seen in attempt_02 (verified in transcript)
- A Bash command that chained a trailing `echo` triggered a permission prompt. Keep verification commands to one purpose each.
- Writing a scratch script to a path outside the workspace was denied. Run checks inline with `python3 -c` from the workspace instead.
- A parse error came from a multi-statement inline command. Keep each `python3 -c` simple.
