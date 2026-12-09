# Open questions

- **Conflicting attempt_01 verdict:** The stored pitfall says 3/4 with FAIL M1.boundary. The session file says 4/4 passed, with an empty transcript and 0 turns. Which is right is unresolved.
- **Missing sessions:** Only one session file (attempt_01) is present. Notes about attempt_02 (the `<=` fix, 10 turns, 4/4) come from memory and cannot be checked here.
- **AC-1.3 (release decision is a recommendation only):** Still unverified. The SPEC.md excerpt in the attempt_02 note was truncated. The claim that `decide()` has no side effects is the agent's assertion, not a verified spec line.
- **Verifier `__pycache__/` behavior:** Unknown. The agent used `python3 -B` and no cache appeared in its listing.
- **Coverage:** M1 only. Patterns beyond M1 cannot be established.
