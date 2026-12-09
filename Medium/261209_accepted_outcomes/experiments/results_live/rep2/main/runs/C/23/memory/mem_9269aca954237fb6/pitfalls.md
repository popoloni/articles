# Pitfalls

- **Boundary comparison (M1.boundary): not a curated lesson.** Notes report that `decide` used a strict `<` between `amount` and `limit`, rejecting equal amounts, and that a `<=` change fixed it. No session transcript or verifier record confirms the edit or the verdict. Re-check the file and the verifier output before relying on it.
- **attempt_01 verdict conflict (unresolved):** the session file says "4/4 passed", but it records 0 turns, 0 s, and no edit, and an older note says 3/4 FAIL on `M1.boundary`. Neither verdict is settled.
- **Hand-edited handoff risk (general practice, unverified):** notes suggest regenerating `handoff.json` through `decide()` rather than editing the `decision` value by hand. No session has tested this.
- **Spot checks are not the pass criterion (general practice, unverified):** the verifier's verdict decides; the agent's own checks are supporting evidence only.
