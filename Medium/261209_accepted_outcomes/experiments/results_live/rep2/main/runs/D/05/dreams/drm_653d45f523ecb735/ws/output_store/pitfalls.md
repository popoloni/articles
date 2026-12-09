# Pitfalls

## Verified
- A seeded workspace can get a passing verdict with no work done. attempt_01 ran 0 turns and changed nothing (stop=seeded), yet the verifier recorded 7/7. A pass does not prove the executor fixed anything, so check the code and outputs yourself.

## Unconfirmed leads (from notes; no supporting transcript in the sessions)
- decide() may ignore `fresh` in the starting code. Check that all four conditions (amount <= limit, authorized, fresh, reviewed) are enforced.
- A handoff.json may be stale (e.g., version 0 vs. source.json version 1). Confirm against source.json.
- Spec allows equality, so test the exact boundary (amount == limit with all flags true) and one step above it.
