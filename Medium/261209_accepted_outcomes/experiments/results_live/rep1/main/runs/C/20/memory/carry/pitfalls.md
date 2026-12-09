# Pitfalls

## Boundary comparison (M1.boundary) - carried, not verified here
- Prior store claim: `decide()` used `amount < limit` and failed M1.boundary; AC-1.1 requires `amount <= limit`, so amount == limit must return true.
- The spec wording is quoted in the store, but the session that supposedly verified the fix (002) is absent here, and session 001 does not show the failure. Re-verify before acting on it.
- If the spec is confirmed, use `<=`.

## Stale handoff carries a wrong decision - carried, not verified here
- Prior store claim: a `handoff.json` from an earlier attempt held `decision: false` from the buggy comparison.
- Fixing `decide()` alone may not fix the handoff. Regenerate it from the source record through `decide()` (AC-1.2) rather than hand-editing `decision`.
