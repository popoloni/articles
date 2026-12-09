# Open questions

- **attempt_01 verdict conflict:** the session file says 4/4 passed (0 turns, no edit); an older pitfalls note says 3/4 FAIL on `M1.boundary`. Check against the verifier record.
- **attempt_02 transcript missing:** its claims (`<=` fix, 4/4 verdict, SPEC AC-1.1 wording) come only from carried-forward notes. Promote none of them until a transcript or verifier record confirms them.
- **AC-1.3 (release decision is a recommendation only, no side effects):** unverified; the SPEC excerpt in the notes was truncated.
- **`__pycache__/` behavior:** unknown; the `python3 -B` workaround was never tested.
- **Coverage:** one session, M1 only, no transcript body. No cross-session pattern exists yet.
