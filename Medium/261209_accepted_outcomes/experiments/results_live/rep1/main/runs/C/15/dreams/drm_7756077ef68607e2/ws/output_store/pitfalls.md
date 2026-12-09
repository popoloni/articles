# Pitfalls

## Spec-backed checks (not yet verified by a passing session)
- Boundary: AC-1.1 allows equality. `decision.py` must use `amount <= limit`, not `<`. Check: 304 vs 304 returns true; 304 vs 303 returns false. The earlier note that this was a verified fix comes from a session file that is not in this store, so treat it as unconfirmed.
- Handoff: do not hand-edit `handoff.json`. Regenerate its `decision` by passing the source record through `decide()` (AC-1.2).
