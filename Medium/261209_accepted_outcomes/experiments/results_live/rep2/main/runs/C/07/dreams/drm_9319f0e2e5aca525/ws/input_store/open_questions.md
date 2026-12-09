# Open questions (not curated as lessons)

## Resolved
- **Boundary comparison (AC-1.1):** Resolved. The attempt_01 session file shows 3/4 with FAIL M1.boundary, not 4/4. attempt_02 changed `<` to `<=` and reached 4/4. The earlier "attempt_01 passed 4/4" entry is contradicted and has been removed.
- **attempt_02 details:** Now verified from its session file (10 turns, 4/4).

## Unverified candidates (not confirmed by any session)
- The release decision is a recommendation only (AC-1.3). The spec excerpt in attempt_02 was truncated before AC-1.3, so no session confirms this.
- Run one simple Bash command per call. A batched multi-check command gave a parse error in attempt_02, according to the prior store log. The attempt_02 transcript does not show this error.
- Cleanup: the verifier's import checks may create `__pycache__/`. attempt_02 avoided it with `-B`, but no session shows the verifier's behavior.
- The agent did not run the verifier's tests itself in attempt_02 (its own words). Whether the 4/4 verdict covers all checks is not shown.
