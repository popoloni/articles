# Open questions

- **attempt_01 verdict conflict:** session file says 4/4 passed (0 turns, no edit); older pitfalls note says 3/4 FAIL `M1.boundary`. Needs checking against the verifier record.
- **attempt_02 transcript missing:** its claims (`<=` fix, 4/4 verdict, SPEC AC-1.1 wording) are carried forward from notes; no transcript for it is in sessions/. Treat as unverified until a transcript or verifier record is available.
- **AC-1.3 (release decision is a recommendation only, no side effects):** still unverified. The SPEC.md excerpt in the attempt_02 notes was truncated.
- **`__pycache__/` behavior:** unknown. The agent used `python3 -B` and no cache appeared in its listing; no run tested this directly.
- **Coverage:** only M1 has been seen.
