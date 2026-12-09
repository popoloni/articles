# Open questions

- **attempt_01 cause:** Verifier 3/4 with FAIL M1.boundary; 0 turns, stop=seeded, no transcript. Whether the boundary bug was ever addressed in that attempt is unknown.
- **AC-1.3 (release decision is a recommendation only):** Still unverified; the SPEC.md excerpt in attempt_02 was truncated. attempt_02 claimed `decide()` has no side effects, but that is the agent's assertion, not a verified spec line.
- **Verifier `__pycache__/` behavior:** Unknown. The agent used `python3 -B` and no cache appeared in its listing.
- **Dropped unverified notes:** the R12 example, the R08 claim, the chained-Bash approval note, and the helper-file note are not supported by any current session, so they are not kept.
- **Coverage:** Two sessions, both M1. Patterns beyond M1 cannot be established.
