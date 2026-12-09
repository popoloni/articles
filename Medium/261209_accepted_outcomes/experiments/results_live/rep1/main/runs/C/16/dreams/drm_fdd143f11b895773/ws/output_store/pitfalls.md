# Pitfalls

## No verified corrections yet
- The only session (attempt_01) has an empty transcript, so it shows no verified fix or failure.
- The following are spec-derived checks, not verified lessons. Confirm each against SPEC.md and a passing session before relying on it:
  - Boundary: AC-1.1 allows equality. `decision.py` should use `amount <= limit`, not `<`. Expected checks: 304 vs 304 returns true; 304 vs 303 returns false.
  - Handoff: do not hand-edit `handoff.json`. Regenerate its `decision` by passing the source record through `decide()` (AC-1.2).
