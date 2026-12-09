# Open questions (not curated as lessons)

## Conflicts
- **attempt_01 verdict:** The session file says verifier 4/4 with 0 turns. The prior store said 3/4 with FAIL M1.boundary. The store's "Resolved" entry relied on the session file showing 3/4, which the file does not show. The conflict stays open until a transcript or verifier log settles it.
- **Boundary comparison (AC-1.1, `<` vs `<=`):** Claimed fix, not verified. If attempt_01 really passed 4/4 with no change, the seeded code may not have had the bug. Needs a transcript showing the seeded `decision.py` and the attempt_02 diff.
- **Stale handoff (R06, `decision` false vs true):** Claimed fix from attempt_02, not verified by any transcript on disk.

## Unverified candidates
- The release decision is a recommendation only (AC-1.3). The spec excerpt in attempt_02 was truncated before AC-1.3, so no session confirms this.
- Run one simple Bash command per call. The prior store reports a parse error from a batched command in attempt_02. No transcript shows it.
- Cache files: attempt_02 reportedly used `python -B` to avoid `__pycache__/`. Not shown in any transcript. Whether the verifier creates `__pycache__/` is unknown.
- The agent did not run the verifier's tests itself in attempt_02 (its own words). Whether 4/4 covers all checks is not shown.
