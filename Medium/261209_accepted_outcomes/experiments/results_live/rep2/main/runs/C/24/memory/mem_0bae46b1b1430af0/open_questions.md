# Open questions

- **Resolved: attempt_01 verdict.** The session record shows 3/4 with FAIL M1.boundary, not 4/4. The old 4/4 claim was wrong and is removed. Attempt_02 is the 4/4 pass.
- **Resolved: attempt_02 claims.** Its transcript is now present. The `<=` fix, the 4/4 verdict, and the AC-1.1 wording are confirmed.
- **Still unverified: AC-1.3** (release decision is a recommendation only, with no side effects). The SPEC excerpt in the transcript was truncated.
- **Still unverified: `__pycache__/` behavior.** Attempt_02 used `python3 -B`, but no session checked whether it changed anything.
- **Coverage:** two sessions, both M1. Both attempts turn on the same boundary comparison. No cross-session pattern beyond that is established.
