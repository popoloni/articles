# Pitfalls that failed the verifier

- **Missing debug hooks crash whole criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" and failed AC-13.4/13.5/13.6 (120/123). Check every hook named in §14.10 exists, by name, before you finish.
- **Glitch speed reported vs applied (M14, AC-14.2).** Attempts 1 and 2 both stayed at 128/129 with "expected 18, got 6". Attempt 1 applied ×3 only to movement and reported the base speed. Attempt 2 could not reproduce the failure, changed nothing, and the criterion still failed. Attempt 3 passed 129/129 after `glitchSpeed` reported the effective speed (base × 3 during catch-up) and the glitch moved by that value / 60. A passing self-check is not enough: the verifier's expected value decides.
- **Check your own harness arithmetic.** M14 attempt 1 wrote a check with the wrong tick count and lost two edits to it. Derive expected values from the spec formula first. Speed reaches the cap of 6 only at playTicks ≥ 9600 (floor(9600/600) = 16, 2 + 0.25 × 16 = 6).
- **Harness phase.** The glitch does not move during `ready`, which lasts 120 ticks. Step until `phase === 'playing'` before measuring glitch movement.
- **Catch-up measurements drift.** Spark moving north leaves catch-up (glitchY − y ≤ 20), so long windows give smaller deltas (12.8 instead of 18). Hold Spark still, or measure per tick, when testing catch-up.
- **Chunk row mapping.** Use chunk index = floor(−y / 16) for rows y ≤ 0. A harness formula of `-(y+15)` was off by one chunk. Before changing the engine, check the failing expectation against the spec.
- **Walls block expected positions.** Spark stopping at (13, −5) was correct because a wall stops it (§5.6). Do not change the engine to reach a position the walls forbid.
- **Templates must be exact.** Copy §14.11 by script from SPEC.md, not by hand. Each row must be 27 characters, both edges walls, and rows must match the spec text.
- **Static checks scan comments too.** A header comment containing `Math.random` failed the AC-12.5 grep. Describe the rule in words. Keep banned tokens (`Math.random`, and also `Date.now`, `performance.now`, `setTimeout`, `setInterval` as a precaution) out of `js/` and `index.html`, comments included.
- **Classic regressions.** The M13 and M14 attempts ran only spot checks of M1–M12. Run a broader classic check before finishing.
- **3D view.** `step()` has no try/catch and its renderers read only classic fields. Endless code must not dereference classic-only fields.
