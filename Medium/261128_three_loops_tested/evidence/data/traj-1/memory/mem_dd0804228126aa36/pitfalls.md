# Pitfalls that failed the verifier

- **Missing debug hooks crash whole criteria.** The M13 attempt that lacked `clearDrones` failed AC-13.4, 13.5 and 13.6 with "S.debug.clearDrones is not a function" (120/123). Every hook named in §14.10 must exist before you finish. Check the list against the code by name, and keep the hook a no-op in classic mode.
- **Static checks scan comments too.** A header comment containing the literal `Math.random` failed the static grep for the no-Math.random rule (AC-12.5). Describe the rule in words ("seeded randomness only"). Do not write banned tokens anywhere in `js/` or `index.html`.
- **Uninitialised state fields.** `newEndless` left `distance` undefined, so it never updated. Initialise every field that `getState` reports.
- **Chunk row mapping.** Use the §14 mapping (chunk index = floor(-y / 16) for rows y ≤ 0). A test-harness formula with `-(y+15)` was off by one chunk. Before "fixing" the engine, check the failing expectation against the spec.
- **Expected positions can be blocked by walls.** Spark stopping at (13, −5) was correct because a wall stops it there under the turn/stop rule (§5.6). Do not change the engine to hit a position the walls forbid.
- **Templates must be exact.** Copy §14.11 templates by script from SPEC.md, not by hand. Check that every row is 27 characters, both edges are walls, and the rows match the spec text.
- **Classic regressions.** Neither attempt re-ran the full M1–M12 criteria. Only spot-checks were run. Run a broader classic check before finishing.
- **3D view.** `step()` in the 3D view has no try/catch, and its renderers read only classic fields. Stepping an endless game in 3D view threw no errors in the check. Keep endless code from dereferencing classic-only fields in the renderers.
